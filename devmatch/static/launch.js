// Record only coarse channel totals. Never transmit filters or visitor IDs.
function countAction(event) {
  if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return;
  try {
    const key = 'dm.count.' + event;
    if (sessionStorage.getItem(key)) return;
    const source = new URLSearchParams(location.search).get('src');
    const known = ['sideproject','opensource','dev','hn','producthunt','github'];
    const channel = sessionStorage.getItem('dm.source') || (known.includes(source) ? source : 'other');
    sessionStorage.setItem('dm.source', channel);
    sessionStorage.setItem(key, '1');
    fetch('/api/audience', {
      method:'POST', keepalive:true,
      headers:{'Content-Type':'application/json','X-Visit-Token':document.body.dataset.visit},
      body:JSON.stringify({channel,event})
    }).catch(() => {});
  } catch { /* Analytics is optional when browser storage is restricted. */ }
}

select('#audience').ontoggle = async event => {
  if (!event.target.open) return;
  const channels = select('#channels');
  channels.textContent = 'Loading…';
  try {
    const response = await fetch('/api/audience');
    const rows = await response.json();
    channels.replaceChildren();
    if (!rows.length) line(channels,'No activity yet.');
    for (const channel of new Set(rows.map(row => row.channel))) {
      line(channels, channel === 'other' ? 'Direct or other' : channel, 'strong');
      line(channels, rows.filter(row => row.channel === channel)
        .map(row => row.event + ' × ' + row.total).join(' · '));
    }
  } catch { channels.textContent = 'Activity unavailable.'; }
};

const remember = select('#remember');
const filterKey = 'devmatch.filters.v1';
function persistFilters() {
  try {
    if (remember.checked) {
      localStorage.setItem(filterKey, JSON.stringify(Object.fromEntries(new FormData(searchForm))));
    } else localStorage.removeItem(filterKey);
  } catch {
    remember.checked = false;
    remember.parentElement.append(' · Storage unavailable');
  }
}
remember.onchange = persistFilters;
function restoreFilters() {
  try {
    const filters = JSON.parse(localStorage.getItem(filterKey));
    if (filters) {
      remember.checked = true;
      searchForm.elements.language.value = filters.language || '';
      searchForm.elements.topic.value = filters.topic || '';
    }
  } catch { /* Use the default discovery feed. */ }
}

function weeklyPicks(issues) {
  const box = select('#picks-week');
  box.replaceChildren();
  const week = Math.floor((Date.now() - Date.UTC(1970,0,5)) / 604800000);
  const candidates = [...issues].sort((a,b) => matchIssue(b).score - matchIssue(a).score).slice(0,9);
  if (!candidates.length) return line(box, 'Search for open issues to see picks.');
  for (let i=0; i<Math.min(3,candidates.length); i++) {
    const issue = candidates[(week+i) % candidates.length];
    const link = line(box, issue.repository + ' · ' + issue.title, 'a');
    link.href = issue.url;
    link.target = '_blank';
    link.rel = 'noreferrer';
    line(box, matchIssue(issue).reason);
  }
}

const tour = select('#demo');
let step = 0;
const steps = [
  ['Choose a language','Python  ·  good first issue','Start with a language you know. Beginner issues are marked by the project’s maintainers.','See a sample match'],
  ['Review the task','Example · Fix a broken link in the setup guide','Open the contribution guide. Check whether someone already claimed the issue and read the project’s instructions.','Save example'],
  ['Build a shortlist','★ Sample saved · demo only','Real saves appear under Saved issues. Guests can return in the same browser. Open GitHub to confirm the issue is still available.','Try beginner issues']
];
function showStep() {
  select('#step').textContent = 'DEMO · ' + (step+1) + ' / 3';
  const [title,example,explain,next] = steps[step];
  select('#demo-title').textContent = title;
  select('#example').textContent = example;
  select('#explain').textContent = explain;
  select('#advance').textContent = next;
  select("#advance").disabled = step === 2 && searchForm.querySelector("button").disabled;
}
select('#tour').onclick = () => {
  step = 0;
  showStep();
  tour.showModal();
  countAction('demo');
};
select('#advance').onclick = () => {
  if (++step < steps.length) return showStep();
  tour.close();
  select('#begin').click();
};
select('#begin').onclick = () => {
  searchForm.elements.topic.value = 'label:"good first issue"';
  location.hash = 'discover';
  searchForm.requestSubmit();
};
const copyProfile = select('#copy-link');
if (copyProfile) copyProfile.onclick = async () => {
  const url = select('#public-link').href;
  try {
    await navigator.clipboard.writeText(url);
    copyProfile.textContent = 'Link copied';
  } catch { prompt('Copy your public profile URL', url); }
};
document.addEventListener('click', event => {
  if (event.target.closest('.feedback')) countAction('feedback');
  if (event.target.closest('.issue-card a, #picks-week a')) countAction('open');
});
countAction('visit');
