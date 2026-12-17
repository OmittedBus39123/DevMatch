let preferences = [];
let viewer = '';
let aiEnabled = false;
const select = selector => document.querySelector(selector);

function personalize(data) {
  preferences = [...new Set([data.skills, data.interests].join(',').toLowerCase()
    .split(',').map(term => term.trim()).filter(Boolean))];
  renderIssues(latestIssues);
}

function checklist(issue) {
  const labels = (issue.labels || []).join(' ').toLowerCase();
  const advanced = /advanced|complex|hard|expert/.test(labels);
  const beginner = /good first issue|beginner|easy/.test(labels);
  const level = advanced ? 'Advanced' : beginner ? 'Beginner' : 'Intermediate';
  const advice = /doc|readme/i.test(issue.title) ? 'Preview the documentation and verify examples.' :
    /bug|fix/i.test(issue.title) ? 'Reproduce the bug and add a regression test.' :
    'Identify the affected module and write a small test for the desired behavior.';
  return `<details class="guide"><summary>${level} · Contribution guide</summary>
    <p>Difficulty estimate based on ${advanced || beginner ? 'difficulty labels' : 'no explicit difficulty label'}. Confirm scope with the maintainer.</p>
    <ol><li>Check the contribution guide in ${escapeHTML(issue.repository)} and confirm the issue is available.</li>
    <li>${advice}</li><li>Run the project checks and link issue #${Number(issue.number)} in your pull request.</li></ol>
    ${aiEnabled ? '<button class="ai">Send title and up to 500 issue characters to OpenAI for guidance</button><p role="status"></p>' : ''}
    </details>`;
}

function bindGuides(container, issues) {
  container.querySelectorAll('.ai').forEach((button, index) => {
    button.onclick = async () => {
      const {title, body} = issues[index];
      button.disabled = true;
      const output = button.nextElementSibling;
      output.textContent = 'Preparing guidance…';
      try { output.textContent = (await api('/guide', 'POST', {title, body})).text; }
      catch (error) { output.textContent = error.message; }
      finally { button.disabled = false; }
    };
  });
}

function line(parent, text, tag = 'p') {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}

function action(parent, label, handler) {
  const button = line(parent, label, 'button');
  button.type = 'button';
  button.className = 'small-action';
  button.onclick = async () => {
    button.disabled = true;
    try { await handler(); }
    catch (error) { alert(error.message); }
    finally { button.disabled = false; }
  };
  return button;
}

function developerStats(parent, name) {
  const button = action(parent, 'GitHub stats · @' + name, async () => {
    const data = await api('/stats/' + encodeURIComponent(name));
    button.replaceWith(line(document.createDocumentFragment(),
      data.public_repos + ' public repositories · ' + data.followers + ' followers · ' + data.following + ' following' +
      (data.streak == null ? '' : ' · ' + data.streak + ' consecutive contribution days through today (last 100 public GitHub events, UTC)')));
  });
}

async function change(path, data) {
  await api(path, 'POST', data);
  await posts();
}

function threadControls(article, post, network) {
  const like = network.likes.find(item => item.thread === post.id);
  const total = (like?.total || 0) + ' likes';
  const thread = '/threads/' + post.id;
  if (viewer) {
    action(article, (like?.mine ? 'Unlike' : 'Like') + ' · ' + total,
      () => change(thread, {action: like?.mine ? 'unlike' : 'like'}));
    if (viewer !== post.username) {
      const following = network.following.some(row => row.username === post.username);
      action(article, (following ? 'Unfollow @' : 'Follow @') + post.username,
        () => change('/developers/' + encodeURIComponent(post.username), {follow: !following}));
    }
  } else line(article, total);
  const details = line(article, '', 'details');
  line(details, 'About @' + post.username, 'summary');
  details.ontoggle = async () => {
    if (!details.open || details.childElementCount > 1) return;
    try {
      const {profile} = await api('/profiles/' + encodeURIComponent(post.username));
      line(details, [profile.display_name, profile.bio, profile.skills, profile.interests].filter(Boolean).join(' · '));
      developerStats(details, post.username);
    } catch (error) { line(details, error.message); }
  };
  for (const reply of network.replies.filter(row => row.thread === post.id)) {
    line(article, '@' + reply.username + ' · ' + reply.body).className = 'reply';
  }
  if (viewer) {
    const form = line(article, '', 'form');
    form.className = 'repo-form';
    const input = line(form, '', 'input');
    input.placeholder = 'Reply to @' + post.username;
    input.setAttribute('aria-label', input.placeholder);
    input.required = true;
    input.maxLength = 1000;
    const submit = line(form, 'Reply', 'button');
    form.onsubmit = async event => {
      event.preventDefault();
      submit.disabled = true;
      try { await change(thread, {action:'reply', body:input.value}); }
      catch (error) { alert(error.message); }
      finally { submit.disabled = false; }
    };
  }
}

function renderNetwork(data, metrics) {
  aiEnabled = data.ai;
  const grid = select('#metrics');
  grid.replaceChildren();
  for (const key of ['registered_contributors','issues_saved','repository_follows','discussions']) {
    const cell = line(grid, '', 'div');
    line(cell, metrics[key], 'strong');
    line(cell, key.replaceAll('_',' '), 'span');
  }
  const inbox = select('#inbox');
  inbox.replaceChildren();
  if (viewer) {
    line(inbox, 'Discussion streak · ' + data.streak + ' days through today (UTC)');
    line(inbox, 'Notifications (' + data.alerts.length + ')', 'h3');
    for (const item of data.alerts) line(inbox, item.message);
    if (data.alerts.length) action(inbox, 'Clear notifications', () => change('/dismiss', {through:data.alerts[0].id}));
  }
  const picks = select('#picks');
  picks.replaceChildren();
  for (const project of data.projects) {
    const link = line(picks, project.repository, 'a');
    link.href = 'https://github.com/' + project.repository;
  }
  if (!data.projects.length) line(picks, 'Reviewed projects will appear here.');
  select('#review').hidden = !data.moderator;
  const queue = select('#queue');
  queue.replaceChildren();
  function review(id, label) {
    action(queue, label, () => {
      if (confirm(label + ' this item?')) return change('/review/' + id, {action:label.toLowerCase()});
    });
  }
  for (const project of data.pending) {
    line(queue, project.repository, 'a').href = 'https://github.com/' + project.repository;
    review(project.id,'Approve');
    review(project.id,'Reject');
  }
  for (const report of data.reports) {
    line(queue, '#' + report.discussion_id + ' · ' + report.title + ' · ' + report.reason);
    review(report.discussion_id,'Dismiss');
    review(report.discussion_id,'Remove');
  }
  if (!queue.children.length) line(queue, 'No pending reviews.');
}

const submission = select('#submit-project');
if (submission) submission.onsubmit = async event => {
  event.preventDefault();
  try {
    await change('/projects', Object.fromEntries(new FormData(submission)));
    submission.reset();
    select('#submission').textContent = 'Submitted for moderator review.';
  } catch (error) { select('#submission').textContent = error.message; }
};
