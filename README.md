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

Copy `.env.example` to `.env` and configure values in your local environment (do not commit secrets):

- `SECRET_KEY`: a long, random secret used to sign sessions.
- `GITHUB_CLIENT_ID`: GitHub OAuth App client ID.
- `GITHUB_CLIENT_SECRET`: GitHub OAuth App client secret.
- `GITHUB_REDIRECT_URI`: optional full callback URL. Locally, use `http://127.0.0.1:5000/auth/github/callback`.
- `DATABASE_PATH`: SQLite database file path; defaults to `devmatch.sqlite3`.

Create a GitHub OAuth App in your GitHub developer settings. Set its callback URL to `http://127.0.0.1:5000/auth/github/callback` for local development, or the matching HTTPS URL for production. The app requests only the `read:user` scope. Never paste OAuth secrets into issues, pull requests, source files, or chat.

## Database and deployment notes

The community API initializes its SQLite tables automatically. For local development, the default database file is convenient. For a hosted demo, set `DATABASE_PATH` to a persistent writable disk location. A temporary or ephemeral filesystem can lose profiles, bookmarks, follows, and discussions after a restart. For a larger public launch, migrate to managed PostgreSQL, add backups, and review the security checklist in the roadmap before inviting broad public use.

The included Render configuration is deployment scaffolding, not a live deployment. You still need to create/configure the hosting service, persistent storage or a managed database, OAuth callback, and private environment variables.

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

This is an early-stage project. AI-assisted contribution guidance, personalized matching, discussion replies/reactions, moderator tools, richer analytics, account export/deletion, production PostgreSQL, and public deployment remain planned. See [ROADMAP.md](ROADMAP.md) and [COMMUNITY_GUIDELINES.md](COMMUNITY_GUIDELINES.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), check [open issues](https://github.com/OmittedBus39123/DevMatch/issues), create a focused branch, run tests, and open a pull request.

## License

MIT. See [LICENSE](LICENSE).

DevMatch uses the public GitHub REST API and is not affiliated with, sponsored by, or endorsed by GitHub.
