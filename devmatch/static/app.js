const searchForm = document.querySelector('#search-form');
const statusBox = document.querySelector('#status');
const resultsBox = document.querySelector('#results');
const paginationBox = document.querySelector('#pagination');
const repoForm = document.querySelector('#repo-form');
const repoResult = document.querySelector('#repo-result');

function escapeHTML(value='') {
  return String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}
function readableDate(value) {
  if (!value) return 'Recently updated';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Recently updated' : \`Updated \${date.toLocaleDateString()}\`;
}
function setSearchLoading(loading) {
  const button = searchForm.querySelector('button[type="submit"]');
  button.disabled = loading;
  button.setAttribute('aria-busy', String(loading));
  resultsBox.classList.toggle('is-loading', loading);
  if (loading) {
    resultsBox.innerHTML = '<div class="loading-indicator"><span class="spinner" aria-hidden="true"></span><span>Finding issues on GitHub…</span></div>';
    paginationBox.innerHTML = '';
  }
}
function renderPagination(data) {
  const previousDisabled = data.page <= 1;
  const nextDisabled = !data.has_more;
  paginationBox.innerHTML = \`
    <button type="button" class="page-button" data-page="\${data.page - 1}" \${previousDisabled ? 'disabled' : ''}>← Previous</button>
    <span class="page-count">Page \${data.page}</span>
    <button type="button" class="page-button" data-page="\${data.page + 1}" \${nextDisabled ? 'disabled' : ''}>Next →</button>\`;
  paginationBox.querySelectorAll('button[data-page]').forEach(button => {
    button.addEventListener('click', () => loadIssues(Number(button.dataset.page)));
  });
}
async function loadIssues(page=1) {
  setSearchLoading(true);
  statusBox.textContent = 'Searching public GitHub issues…';
  const params = new URLSearchParams(new FormData(searchForm));
  params.set('page', String(page));
  try {
    const response = await fetch(\`/api/issues?\${params}\`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Search failed.');
    if (!data.issues.length) {
      statusBox.textContent = page > 1 ? 'There are no more issues on this page.' : 'No matching issues found. Try a broader topic or another language.';
      resultsBox.innerHTML = '';
      paginationBox.innerHTML = '';
      return;
    }
    statusBox.textContent = \`Found \${data.count.toLocaleString()} matching issue\${data.count === 1 ? '' : 's'} on GitHub.\`;
    resultsBox.classList.remove('is-loading');
    resultsBox.innerHTML = data.issues.map(issue => \`
      <article class="issue">
        <h3><a href="\${escapeHTML(issue.url)}" target="_blank" rel="noreferrer">\${escapeHTML(issue.title)}</a></h3>
        <div class="meta"><span>\${escapeHTML(issue.repository)} #\${issue.number}</span><span>\${issue.comments} comments</span><span>\${readableDate(issue.updated_at)}</span></div>
        <div class="tags">\${issue.labels.map(label => \`<span class="tag">\${escapeHTML(label)}</span>\`).join('')}</div>
        \${issue.body ? \`<p>\${escapeHTML(issue.body)}\${issue.body.length >= 500 ? '…' : ''}</p>\` : ''}
      </article>\`).join('');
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

repoForm.addEventListener('submit', async event => {
  event.preventDefault();
  const button = repoForm.querySelector('button');
  button.disabled = true;
  repoResult.textContent = 'Loading repository…';
  const name = document.querySelector('#repo-name').value.trim();
  try {
    const response = await fetch(\`/api/repository?name=\${encodeURIComponent(name)}\`);
    const repo = await response.json();
    if (!response.ok) throw new Error(repo.error || 'Could not load repository.');
    repoResult.innerHTML = \`<article class="repo-card"><h3><a href="\${escapeHTML(repo.url)}" target="_blank" rel="noreferrer">\${escapeHTML(repo.name)} ↗</a></h3><p>\${escapeHTML(repo.description)}</p><div class="stats"><span>★ \${repo.stars.toLocaleString()} stars</span><span>\${escapeHTML(repo.language)}</span><span>\${repo.open_issues} open issues</span><span>\${escapeHTML(repo.license)}</span></div></article>\`;
  } catch (error) {
    repoResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
