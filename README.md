# DevMatch

**Find an issue. Make an impact. Build together.**

DevMatch is an open-source developer discovery platform. Find public GitHub issues, explore projects, save opportunities to your account, follow repositories, and build a contributor profile.

![DevMatch discovery dashboard](docs/dashboard.png)

## Current features

- Search open, unassigned GitHub issues labelled `good first issue` or `help wanted`.
- Filter by programming language and topic; sort by transparent relevance, recent activity, or discussion.
- Explore public repository details.
- Save issues in the browser when signed out; sync saved issues to your account when signed in.
- Sign in with GitHub OAuth.
- Create a contributor profile with a display name, short bio, skills, and interests.
- Follow repositories.
- Browse and create community discussions; report posts that need moderator attention.
- Earn starter achievements for saving issues, following projects, and starting discussions.
- View aggregate DevMatch activity metrics.

The relevance score is a lightweight, explainable heuristic. It is **not an AI model** and does not guarantee that an issue is a good fit.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/OmittedBus39123/DevMatch.git
cd DevMatch
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Configuration

Use `.env.example` as a reference and export values in your shell (do not commit secrets):

- `SECRET_KEY`: a long, random secret used to sign sessions.
- `GITHUB_CLIENT_ID`: GitHub OAuth App client ID.
- `GITHUB_CLIENT_SECRET`: GitHub OAuth App client secret.
- `GITHUB_REDIRECT_URI`: optional full callback URL. Locally, use `http://127.0.0.1:5000/auth/github/callback`.
- `DATABASE_PATH`: SQLite database file path; defaults to `devmatch.sqlite3`.

Create a GitHub OAuth App in your GitHub developer settings. Set its callback URL to `http://127.0.0.1:5000/auth/github/callback` for local development, or the matching HTTPS URL for production. The app requests only the `read:user` scope. Never paste OAuth secrets into issues, pull requests, source files, or chat.

## Database and deployment notes

The app creates tables automatically. Set `DATABASE_URL` for PostgreSQL or use `DATABASE_PATH` for local SQLite. Switching databases does not copy existing rows. Back up existing data before changing storage.

### Free Render setup

[Create a Render Blueprint](https://render.com/deploy?repo=https://github.com/OmittedBus39123/DevMatch) from the main branch. Check that both services have a free plan before approving. The Blueprint links PostgreSQL over Render’s internal network, generates a session secret and starts the app in guest mode. Free web services sleep during inactivity. [Free PostgreSQL expires after 30 days](https://render.com/docs/free). Arrange an export before expiry and avoid relying on the free database for long-term data. Check `/health` and `/api/community/analytics` after deployment.

1. To enable accounts, register a GitHub OAuth App using the HTTPS service URL and its `/auth/github/callback` path. Add the three GitHub variables above in Render and redeploy. Update the URLs if you attach a custom domain.
2. For moderation, set `MODERATOR_IDS` to comma-separated numeric GitHub IDs without spaces. By default nobody has review privileges. Moderators see the queue under Community and can approve or reject projects, dismiss reports, or permanently remove reported threads and their replies. Review posts before removal.
3. Optional AI guidance requires `OPENAI_API_KEY` and supports `OPENAI_MODEL` (default `gpt-4.1-mini`). Leave the key unset for free local checklists. Requests can incur charges. Set provider budget limits before enabling. Signed-in users must choose to send each issue. The server allows one request per account per minute.

### Discovery and community

Best match boosts comma-separated profile skills and interests appearing on the current results page. Difficulty uses labels. Project health gives equal weight to recent pushes, licensing, issue tracking and archive status. These estimates do not measure code quality. GitHub streaks count consecutive UTC days through today with pushes, pull requests, reviews, issues or issue comments from up to 100 recent public events. Private work and delayed events may be missing.

Discussion authors can be followed from posts. In-app notifications cover new threads from followed authors and replies to your own threads. The activity dashboard uses DevMatch totals. Project submissions stay private until approved.

## Community API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/community/session` | Sign-in state and CSRF token for the current browser session |
| GET / PUT | `/api/community/profile` | Read or update your contributor profile |
| GET | `/api/community/profiles/<username>` | Read a public profile |
| GET / POST | `/api/community/bookmarks` | List or save account-backed issues |
| DELETE | `/api/community/bookmarks/<issue_id>` | Remove an account-backed saved issue |
| GET / POST | `/api/community/follows` | List or follow repositories |
| DELETE | `/api/community/follows/<owner>/<repo>` | Unfollow a repository |
| GET / POST | `/api/community/discussions` | Browse or create community discussions |
| POST | `/api/community/discussions/<id>/report` | Report a discussion |
| GET | `/api/community/achievements` | View achievement progress |
| GET | `/api/community/analytics` | View aggregate DevMatch activity counts |

State-changing community API requests require the `X-CSRF-Token` header returned by `/api/community/session`. Private account endpoints require GitHub sign-in.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests mock GitHub API requests. Community API tests use an isolated temporary SQLite database.

## Troubleshooting

- **GitHub sign-in unavailable** — Set the OAuth variables in the server environment and restart the app. Check that the callback URL matches the app origin and ends in `/auth/github/callback`.
- **Search stops returning results** — Check the displayed error. If GitHub limits requests, wait before retrying. For an empty result set, clear the topic or language.
- **Bookmarks missing** — Guest saves stay in the original browser. Sign in with the same GitHub account to access account saves. Hosted instances need persistent SQLite storage.

## Project status

Browser checks use Playwright with Chrome or Chromium installed. Run `PYTHONPATH=. python checks/browser.py` after installing Playwright. The test uses a temporary account database and simulated GitHub data. PostgreSQL integration tests require a fresh, disposable database in `TEST_DATABASE_URL` and run with `python -m unittest discover -s tests -p test_network.py`.

See [ROADMAP.md](ROADMAP.md) and [COMMUNITY_GUIDELINES.md](COMMUNITY_GUIDELINES.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), check [open issues](https://github.com/OmittedBus39123/DevMatch/issues), create a focused branch, run tests, and open a pull request.

## License

MIT. See [LICENSE](LICENSE).

DevMatch uses the public GitHub REST API and is not affiliated with, sponsored by, or endorsed by GitHub.
