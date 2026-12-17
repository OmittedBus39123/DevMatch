# DevMatch

**Find your next contribution.**

DevMatch is an open-source discovery platform for developers at every experience level. It helps people discover public GitHub issues, understand why an opportunity may fit their interests, and keep a shortlist of issues to explore.

## Current features

- Search open, unassigned issues labelled `good first issue` or `help wanted`.
- Filter by programming language and topic.
- Browse results with pagination.
- Rank the current result page using transparent relevance signals from search terms, issue text, and labels.
- Save and remove bookmarked issues in browser storage.
- Sort by relevance, recent activity, or discussion count.
- Explore public repository metadata.
- Responsive dark dashboard and accessible status announcements.

**Important:** Search ranking is a lightweight heuristic, not an AI model. Bookmarks currently live in the browser that saved them; they are not synced across devices or accounts.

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

Open http://127.0.0.1:5000 in your browser.

## Deployment

The repository includes a Render Blueprint (`render.yaml`) and a `Procfile` for running Flask with Gunicorn. To create a hosted demo, use Render's Blueprint flow to connect this repository and review the generated service settings before deploying. The blueprint generates a `SECRET_KEY` for the service; never commit real secrets to GitHub. The `/health` endpoint is available for service health checks.

The current hosted demo is intentionally stateless: saved issues stay in each visitor's browser. A persistent database is required before accounts, cross-device bookmarks, profiles, or discussions can be launched.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The tests mock GitHub network requests, so the test suite does not need to call GitHub. GitHub Actions runs the unit test suite on pushes to `main` and feature branches, and on pull requests targeting `main`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/issues?language=Python&topic=documentation&page=1&limit=20` | Search a page of beginner-friendly issues |
| GET | `/api/repository?name=owner/repository` | Retrieve public repository details |

Issue search accepts `page` from 1 to 1000 and `limit` from 1 to 50. The response includes `count`, `page`, `per_page`, and `has_more` fields for pagination.

## Project direction

DevMatch is being built toward a larger developer community with secure accounts, contributor profiles, personalized recommendations, an optional AI contribution assistant, discussions, achievements, leaderboards, and project analytics.

See [ROADMAP.md](ROADMAP.md) for the implementation plan. Planned features are not available yet; the roadmap distinguishes them from completed work.

## Troubleshooting

- **`python` is not found:** Install Python 3.10 or newer and make sure it is available on your command line. On some systems, use `python3`.
- **`No module named flask` or `No module named requests`:** Activate your virtual environment and run `pip install -r requirements.txt` from the project directory.
- **The address is already in use:** Another process may be using port 5000. Stop it before starting DevMatch, or change the port in `app.py`.
- **GitHub says the API rate limit was reached:** DevMatch currently uses the unauthenticated public API. Wait before searching again.
- **A repository cannot be found:** Check that it is public and enter it as `owner/repository`.
- **Search returns no results:** Remove a filter or use a broader topic.

## Contributing

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Check [open issues](https://github.com/OmittedBus39123/DevMatch/issues) before starting a large change.
3. For substantial work, open an issue to discuss the design first.
4. Run the test suite and submit a focused pull request.

Contributions of code, documentation, design feedback, accessibility improvements, and thoughtful issue reports are welcome.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).

## Acknowledgements

DevMatch uses the public GitHub REST API. It is an independent project and is not affiliated with, sponsored by, or endorsed by GitHub.
