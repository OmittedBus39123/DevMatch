# DevMatch

**Find an issue. Make an impact.**

DevMatch is a small open-source discovery tool for people who want to make their first contribution. It searches public GitHub issues labelled `good first issue` or `help wanted`, supports language and topic filters, and provides a quick overview of public repositories.

## Features

- Search open, unassigned issues tagged `good first issue` or `help wanted`.
- Filter searches by programming language and keyword/topic.
- Review issue labels, repository, comment count, update date, and a short description.
- Explore repository stars, primary language, license, topics, and open issue count through the GitHub API.
- Responsive interface with accessible form labels and status announcements.
- Automated tests for the web routes.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/OmittedBus39123/DevMatch.git
cd DevMatch
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/issues?language=Python&topic=documentation` | Search beginner-friendly issues |
| GET | `/api/repository?name=owner/repository` | Retrieve public repository details |

The current version uses GitHub's unauthenticated public REST API. GitHub applies rate limits to unauthenticated requests, so searches may temporarily stop working if the limit is reached. The app does not ask users to enter or store GitHub credentials.

## How to contribute

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Check existing issues before starting a large change.
3. Create a focused branch and make a small, testable improvement.
4. Run the test suite and open a pull request describing what changed and why.

## Project status

This is an early-stage community project. See [ROADMAP.md](ROADMAP.md) for planned work. Features listed as planned are not implemented yet.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).

## Acknowledgements

DevMatch uses the public GitHub REST API. It is an independent project and is not affiliated with, sponsored by, or endorsed by GitHub.
