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
let currentSearch = { language: "", topic: "" };
let accountSaved = null;
let csrf;

function escapeHTML(value = '') {
  return String(value).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
}

function readSavedIssues() {
  if (accountSaved !== null) return accountSaved;
  try {
    const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(parsed) ? parsed.filter(item => item && item.id && item.url) : [];
  } catch {
    return [];
  }
}

function writeSavedIssues(items) {
  if (accountSaved !== null) {
    accountSaved = items;
    renderSavedIssues();
    renderIssues(latestIssues);
    return;
  }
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

async function toggleSaved(issue) {
  const saved = readSavedIssues();
  const id = issueId(issue);
  const next = saved.some(item => item.id === id)
    ? saved.filter(item => item.id !== id)
    : [{ ...issue, id }, ...saved];
  if (accountSaved !== null) {
    try {
      if (isSaved(issue)) await api("/bookmarks/" + encodeURIComponent(id), "DELETE");
      else await api("/bookmarks", "POST", {issue_id:id, issue_url:issue.url, title:issue.title, repository:issue.repository, issue});
    } catch (error) { alert(error.message); return; }
    achievements().catch(showError);
  }
  if (next.length > saved.length) countAction("save");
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
  const words = [title, body, labels, repository].join(' ').toLowerCase();
  const matches = preferences.filter(term => words.includes(term));
  const reasons = [];
  if (matches.length) {
    score += Math.min(30, matches.length * 15);
    reasons.push('Profile: ' + matches.join(', '));
  }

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
  return { score: Math.min(99, score), reason: reasons.join(' · ') || 'Matches open-source discovery filters' };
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
      ${checklist(issue)}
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
  weeklyPicks(issues);
  resultsBox.classList.remove('is-loading');
  resultsBox.innerHTML = sorted.map(issue => issueCard(issue)).join('');
  bindSaveButtons(resultsBox);
  bindGuides(resultsBox, sorted);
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
  bindGuides(savedResults, saved);
}

function setSearchLoading(loading) {
  const button = searchForm.querySelector('button[type="submit"]');
  button.disabled = loading;
  select("#begin").disabled = loading;
  select("#advance").disabled = loading && step === 2;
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
  if (searchForm.querySelector("button").disabled) return;
  latestIssues = [];
  weeklyPicks([]);
  persistFilters();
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
  countAction("search");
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
    repoResult.innerHTML = `<article class="repo-card"><h3><a href="${escapeHTML(repo.url)}" target="_blank" rel="noreferrer">${escapeHTML(repo.name)}</a></h3><p>${escapeHTML(repo.description)}</p><div class="stats"><span>★ ${Number(repo.stars).toLocaleString()} stars</span><span>${escapeHTML(repo.language)}</span><span>${repo.open_issues} open issues</span><span>${escapeHTML(repo.license)}</span></div></article>`;
    if (repo.signals) {
      const health = document.createElement('p');
      health.textContent = 'Project health ' + repo.health + '/100 · 25 points each · ' + (repo.signals.join(' · ') || 'No signals');
      repoResult.append(health);
    }
    if (accountSaved !== null) addFollow(repo.name);
  } catch (error) {
    repoResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

const profile = document.querySelector('#profile-form');
const discussion = document.querySelector('#discussion-form');
const discussionStatus = document.querySelector('#discussion-status');

async function api(path, method = 'GET', body) {
  const response = await fetch('/api/community' + path, {
    method, headers: {'Content-Type':'application/json', 'X-CSRF-Token': csrf || ''},
    body: JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Could not update your account.');
  return data;
}

function showError(error) {
  discussionStatus.textContent = error.message;
}

async function achievements() {
  const data = await api('/achievements');
  document.querySelector('#achievement-list').innerHTML = '<h3>Achievements</h3>' +
    data.achievements.map(a => `<div class="achievement-item"><div><strong>${escapeHTML(a.name)}</strong>
    <p>${escapeHTML(a.description)}</p></div><span>${a.progress} / ${a.target}</span></div>`).join('');
}

async function posts() {
  const [{discussions}, network, metrics] = await Promise.all([api('/discussions'), api('/network'), api('/analytics')]);
  renderNetwork(network, metrics);
  const list = document.querySelector('#discussion-list');
  list.replaceChildren();
  discussionStatus.textContent = discussions.length ? 'Latest discussions' : 'No discussions yet.';
  for (const post of discussions) {
    const article = document.createElement('article');
    article.className = 'discussion-item';
    article.innerHTML = `<span class="discussion-meta">@${escapeHTML(post.username)} · ${escapeHTML(post.topic)}</span>
      <h3>${escapeHTML(post.title)}</h3><p>${escapeHTML(post.body)}</p>`;
    if (accountSaved !== null) {
      const report = document.createElement('button');
      report.textContent = 'Report';
      report.onclick = async () => {
        const reason = prompt('Why are you reporting this discussion?');
        if (!reason) return;
        try {
          await api('/discussions/' + post.id + '/report', 'POST', {reason});
          report.textContent = 'Reported';
          report.disabled = true;
        } catch (error) { alert(error.message); }
      };
      article.append(report);
    }
    threadControls(article, post, network);
    list.append(article);
  }
}

function addFollow(repository) {
  const button = document.createElement('button');
  repoResult.append(button);
  api('/follows').then(({repositories}) => {
    let following = repositories.some(row => row.repository === repository);
    const update = () => button.textContent = following ? 'Unfollow' : 'Follow';
    update();
    button.onclick = async () => {
      button.disabled = true;
      try {
        if (following) await api('/follows/' + repository, 'DELETE');
        else await api('/follows', 'POST', {repository});
        following = !following;
        update();
        await achievements();
      } catch (error) { alert(error.message); }
      finally { button.disabled = false; }
    };
  }).catch(error => button.replaceWith(error.message));
}

profile.onsubmit = async event => {
  event.preventDefault();
  const status = document.querySelector('#profile-status');
  try {
    personalize(await api('/profile', 'PUT', Object.fromEntries(new FormData(profile))));
    status.textContent = 'Public profile saved.';
  } catch (error) { status.textContent = error.message; }
};

discussion.onsubmit = async event => {
  event.preventDefault();
  const submit = discussion.querySelector('button');
  submit.disabled = true;
  try {
    await api('/discussions', 'POST', Object.fromEntries(new FormData(discussion)));
    discussion.reset();
    await Promise.all([posts(), achievements()]);
  } catch (error) { showError(error); }
  finally { submit.disabled = false; }
};

async function init() {
  restoreFilters();
  if (document.querySelector('.logout-form')) {
    accountSaved = [];
    const session = await api('/session');
    csrf = session.csrf_token;
    viewer = session.user.login;
    const {bookmarks} = await api('/bookmarks');
    accountSaved = bookmarks.map(row => ({
      ...row.issue, id:row.issue_id, url:row.issue_url, title:row.title, repository:row.repository
    }));
    discussion.hidden = false;
    await api('/profile').then(data => {
      personalize(data);
      developerStats(document.querySelector('#developer-stats'), data.username);
      for (const field of profile.elements) {
        if (field.name) field.value = data[field.name] || '';
      }
      profile.hidden = false;
      document.querySelector('#profile-status').textContent = 'These details are public.';
    }).catch(showError);
    achievements().catch(showError);
  }
  renderSavedIssues();
  await posts().catch(showError);
  loadIssues();
}

document.querySelectorAll('.quick button').forEach(button => {
  button.onclick = () => {
    if (searchForm.querySelector('button').disabled) return;
    searchForm.elements.language.value = button.textContent;
    searchForm.requestSubmit();
  };
});
function highlightNav() {
  document.querySelectorAll('.nav-link').forEach(link =>
    link.classList.toggle('active', link.hash === (location.hash || '#discover')));
}
window.addEventListener('hashchange', highlightNav);
highlightNav();
init().catch(error => statusBox.textContent = error.message);
