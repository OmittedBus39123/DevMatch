const searchForm = document.querySelector('#search-form');
const statusBox = document.querySelector('#status');
const resultsBox = document.querySelector('#results');
const paginationBox = document.querySelector('#pagination');
const repoForm = document.querySelector('#repo-form');
const repoResult = document.querySelector('#repo-result');
const savedResults = document.querySelector('#saved-results');
const sortOrder = document.querySelector('#sort-order');

const STORAGE_KEY = 'devmatch.savedIssues.v1';
let latestIssues = [];
let currentPage = 1;
let currentSearch = { language: '', topic: '' };\nlet communitySession = { signedIn: false, csrfToken: '' };

function escapeHTML(value = '') {
  return String(value).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
}

function readSavedIssues() {
  try {
    const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(parsed) ? parsed.filter(item => item && item.id && item.url) : [];
  } catch {
    return [];
  }
}

function writeSavedIssues(items) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    renderSavedIssues();
    renderIssues(latestIssues);
  } catch {
    statusBox.textContent = 'Your browser could not save this issue. Check your browser storage settings.';
  }
}

function issueId(issue) {
  return issue.id || (issue.repository + '#' + issue.number);
}

function isSaved(issue) {
  return readSavedIssues().some(saved => saved.id === issueId(issue));
}

function toggleSaved(issue) {
  const saved = readSavedIssues();
  const id = issueId(issue);
  const next = saved.some(item => item.id === id)
    ? saved.filter(item => item.id !== id)
    : [{ ...issue, id }, ...saved];
  writeSavedIssues(next);
}

function updateSavedCounts() {
  const count = readSavedIssues().length;
  document.querySelector('#saved-stat').textContent = count;
  document.querySelector('#saved-nav-count').textContent = count;
  document.querySelector('#saved-section-count').textContent = count + (count === 1 ? ' saved' : ' saved');
}

function readableDate(value) {
  if (!value) return 'Recently updated';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Recently updated' : 'Updated ' + date.toLocaleDateString();
}

function matchIssue(issue) {
  const language = currentSearch.language.toLowerCase().trim();
  const topic = currentSearch.topic.toLowerCase().trim();
  const title = (issue.title || '').toLowerCase();
  const body = (issue.body || '').toLowerCase();
  const labels = (issue.labels || []).join(' ').toLowerCase();
  const repository = (issue.repository || '').toLowerCase();
  let score = 35;
  const reasons = [];

  if (language) {
    const haystack = [title, body, labels, repository].join(' ');
    if (haystack.includes(language)) {
      score += 30;
      reasons.push('Matches ' + currentSearch.language);
    } else {
      score += 8;
    }
  }
  if (topic) {
    const words = topic.toLowerCase().split(/[^a-z0-9+#.-]+/).filter(word => word.length > 1);
    const matched = words.filter(word => [title, body, labels, repository].some(text => text.includes(word)));
    if (matched.length) {
      score += Math.min(35, Math.round(35 * matched.length / Math.max(words.length, 1)));
      reasons.push('Related to ' + matched.slice(0, 3).join(', '));
    }
  }
  if (labels.includes('good first issue')) {
    score += 5;
    reasons.push('Marked beginner-friendly');
  }
  if (labels.includes('help wanted')) score += 3;
  return { score: Math.min(99, score), reason: reasons[0] || 'Matches open-source discovery filters' };
}

function sortedIssues(issues) {
  const items = [...issues];
  if (sortOrder.value === 'recent') {
    return items.sort((a, b) => new Date(b.updated_at || 0) - new Date(a.updated_at || 0));
  }
  if (sortOrder.value === 'comments') {
    return items.sort((a, b) => (b.comments || 0) - (a.comments || 0));
  }
  return items.sort((a, b) => matchIssue(b).score - matchIssue(a).score);
}

function issueCard(issue, showMatch = true) {
  const saved = isSaved(issue);
  const match = matchIssue(issue);
  return `
    <article class="issue-card">
      <div class="issue-card-top"><span class="issue-repo">${escapeHTML(issue.repository)} #${escapeHTML(issue.number)}</span>
        <button type="button" class="save-button ${saved ? 'saved' : ''}" data-save-id="${escapeHTML(issueId(issue))}" aria-label="${saved ? 'Remove saved issue' : 'Save issue'}" title="${saved ? 'Remove from saved' : 'Save issue'}">${saved ? '★ Saved' : '☆ Save'}</button>
      </div>
      <h3><a href="${escapeHTML(issue.url)}" target="_blank" rel="noreferrer">${escapeHTML(issue.title)}</a></h3>
      <div class="meta"><span>${Number(issue.comments || 0)} comments</span><span>${readableDate(issue.updated_at)}</span></div>
      <div class="tags">${(issue.labels || []).map(label => `<span class="tag">${escapeHTML(label)}</span>`).join('')}</div>
      ${issue.body ? `<p class="issue-description">${escapeHTML(issue.body)}${issue.body.length >= 500 ? '…' : ''}</p>` : ''}
      ${showMatch ? `<div class="match-row"><span class="match-meter"><span style="width:${match.score}%"></span></span><span class="match-label">${match.score}% match</span><span class="match-reason">${escapeHTML(match.reason)}</span></div>` : ''}
    </article>`;
}

function bindSaveButtons(container) {
  container.querySelectorAll('[data-save-id]').forEach(button => {
    button.addEventListener('click', () => {
      const id = button.dataset.saveId;
      const issue = [...latestIssues, ...readSavedIssues()].find(item => issueId(item) === id);
      if (issue) toggleSaved(issue);
    });
  });
}

function renderIssues(issues) {
  const sorted = sortedIssues(issues);
  resultsBox.classList.remove('is-loading');
  resultsBox.innerHTML = sorted.map(issue => issueCard(issue)).join('');
  bindSaveButtons(resultsBox);
}

function renderSavedIssues() {
  const saved = readSavedIssues();
  updateSavedCounts();
  if (!saved.length) {
    savedResults.innerHTML = '<div class="empty-state"><span>☆</span><strong>Your shortlist starts here</strong><p>Save an issue from Discover and it will appear here.</p></div>';
    return;
  }
  savedResults.innerHTML = saved.map(issue => issueCard(issue, false)).join('');
  bindSaveButtons(savedResults);
}

function setSearchLoading(loading) {
  const button = searchForm.querySelector('button[type="submit"]');
  button.disabled = loading;
  button.setAttribute('aria-busy', String(loading));
  resultsBox.classList.toggle('is-loading', loading);
  if (loading) {
    resultsBox.innerHTML = '<div class="loading-indicator"><span class="spinner" aria-hidden="true"></span><span>Finding relevant issues on GitHub…</span></div>';
    paginationBox.innerHTML = '';
  }
}

function renderPagination(data) {
  const previousDisabled = data.page <= 1;
  const nextDisabled = !data.has_more;
  paginationBox.innerHTML = `
    <button type="button" class="page-button" data-page="${data.page - 1}" ${previousDisabled ? 'disabled' : ''}>← Previous</button>
    <span class="page-count">Page ${data.page}</span>
    <button type="button" class="page-button" data-page="${data.page + 1}" ${nextDisabled ? 'disabled' : ''}>Next →</button>`;
  paginationBox.querySelectorAll('button[data-page]').forEach(button => {
    button.addEventListener('click', () => loadIssues(Number(button.dataset.page)));
  });
}

async function loadIssues(page = 1) {
  currentPage = page;
  currentSearch = {
    language: searchForm.elements.language.value.trim(),
    topic: searchForm.elements.topic.value.trim()
  };
  setSearchLoading(true);
  statusBox.textContent = 'Searching public GitHub issues…';
  const params = new URLSearchParams(new FormData(searchForm));
  params.set('page', String(page));
  try {
    const response = await fetch('/api/issues?' + params.toString());
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Search failed.');
    latestIssues = data.issues || [];
    document.querySelector('#page-stat').textContent = latestIssues.length;
    document.querySelector('#result-summary').textContent = data.count.toLocaleString() + ' matching public issues · Page ' + data.page;
    if (!latestIssues.length) {
      statusBox.textContent = page > 1 ? 'There are no more issues on this page.' : 'No matching issues found. Try a broader topic or another language.';
      resultsBox.innerHTML = '';
      paginationBox.innerHTML = '';
      return;
    }
    statusBox.textContent = 'Ranked ' + latestIssues.length + ' issues using transparent relevance signals.';
    renderIssues(latestIssues);
    renderPagination(data);
  } catch (error) {
    resultsBox.classList.remove('is-loading');
    resultsBox.innerHTML = '';
    paginationBox.innerHTML = '';
    statusBox.textContent = error.message;
  } finally {
    setSearchLoading(false);
  }
}

searchForm.addEventListener('submit', event => {
  event.preventDefault();
  loadIssues(1);
});

sortOrder.addEventListener('change', () => renderIssues(latestIssues));

repoForm.addEventListener('submit', async event => {
  event.preventDefault();
  const button = repoForm.querySelector('button');
  button.disabled = true;
  repoResult.textContent = 'Loading repository…';
  const name = document.querySelector('#repo-name').value.trim();
  try {
    const response = await fetch('/api/repository?name=' + encodeURIComponent(name));
    const repo = await response.json();
    if (!response.ok) throw new Error(repo.error || 'Could not load repository.');
    repoResult.innerHTML = `<article class="repo-card"><h3><a href="${escapeHTML(repo.url)}" target="_blank" rel="noreferrer">${escapeHTML(repo.name)} ↗</a></h3><p>${escapeHTML(repo.description)}</p><div class="stats"><span>★ ${Number(repo.stars).toLocaleString()} stars</span><span>${escapeHTML(repo.language)}</span><span>${repo.open_issues} open issues</span><span>${escapeHTML(repo.license)}</span></div></article>`;
  } catch (error) {
    repoResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

renderSavedIssues();
