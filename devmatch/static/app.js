const searchForm = document.querySelector('#search-form');
const statusBox = document.querySelector('#status');
const resultsBox = document.querySelector('#results');
const repoForm = document.querySelector('#repo-form');
const repoResult = document.querySelector('#repo-result');

function escapeHTML(value='') {
  return String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}
function readableDate(value) {
  if (!value) return 'Recently updated';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Recently updated' : `Updated ${date.toLocaleDateString()}`;
}

async function searchIssues(page = 1) {
  const button = searchForm.querySelector('button');
  button.disabled = true;
  statusBox.textContent = 'Searching public GitHub issues…';
  resultsBox.innerHTML = '';
  const params = new URLSearchParams(new FormData(searchForm));
  params.set('page', page);
  try {
    const response = await fetch(`/api/issues?${params}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Search failed.');
    if (!data.issues.length) {
      statusBox.textContent = 'No matching issues found. Try a broader topic or another language.';
      return;
    }
    statusBox.textContent = `Found ${data.count} issue${data.count === 1 ? '' : 's'} from GitHub.`;
    resultsBox.innerHTML = data.issues.map(issue => `
      <article class="issue">
        <h3><a href="${escapeHTML(issue.url)}" target="_blank" rel="noreferrer">${escapeHTML(issue.title)}</a></h3>
        <div class="meta"><span>${escapeHTML(issue.repository)} #${issue.number}</span><span>${issue.comments} comments</span><span>${readableDate(issue.updated_at)}</span></div>
        <div class="tags">${issue.labels.map(label => `<span class="tag">${escapeHTML(label)}</span>`).join('')}</div>
        ${issue.body ? `<p>${escapeHTML(issue.body)}${issue.body.length >= 500 ? '…' : ''}</p>` : ''}
      </article>`).join('');
    const pagination = document.createElement('nav');
    pagination.className = 'pagination';
    pagination.setAttribute('aria-label', 'Issue result pages');
    const previous = document.createElement('button');
    previous.type = 'button';
    previous.textContent = '← Previous';
    previous.disabled = !data.has_previous;
    previous.addEventListener('click', () => searchIssues(data.page - 1));
    const pageLabel = document.createElement('span');
    pageLabel.textContent = `Page ${data.page}`;
    const next = document.createElement('button');
    next.type = 'button';
    next.textContent = 'Next →';
    next.disabled = !data.has_next;
    next.addEventListener('click', () => searchIssues(data.page + 1));
    pagination.append(previous, pageLabel, next);
    resultsBox.append(pagination);
  } catch (error) {
    statusBox.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

searchForm.addEventListener('submit', event => {
  event.preventDefault();
  searchIssues();
});

repoForm.addEventListener('submit', async event => {
  event.preventDefault();
  const button = repoForm.querySelector('button');
  button.disabled = true;
  repoResult.textContent = 'Loading repository…';
  const name = document.querySelector('#repo-name').value.trim();
  try {
    const response = await fetch(`/api/repository?name=${encodeURIComponent(name)}`);
    const repo = await response.json();
    if (!response.ok) throw new Error(repo.error || 'Could not load repository.');
    repoResult.innerHTML = `<article class="repo-card"><h3><a href="${escapeHTML(repo.url)}" target="_blank" rel="noreferrer">${escapeHTML(repo.name)} ↗</a></h3><p>${escapeHTML(repo.description)}</p><div class="stats"><span>★ ${repo.stars.toLocaleString()} stars</span><span>${escapeHTML(repo.language)}</span><span>${repo.open_issues} open issues</span><span>${escapeHTML(repo.license)}</span></div></article>`;
  } catch (error) {
    repoResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
