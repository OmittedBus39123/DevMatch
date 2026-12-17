# DevMatch

**Find an issue. Make an impact.**

DevMatch is an open-source discovery tool for people who want to make their first contribution. It searches public GitHub issues labelled \`good first issue\` or \`help wanted\`, supports language and topic filters, and provides a quick overview of public repositories.

![DevMatch search interface](docs/images/devmatch-home.png)

## Features

- Search open, unassigned issues tagged \`good first issue\` or \`help wanted\`.
- Filter searches by programming language and keyword/topic.
- Browse search results with Previous and Next pagination controls.
- See issue labels, repository, comment count, update date, and a short description.
- Explore repository stars, primary language, license, topics, and open issue count through the GitHub API.
- Visible loading feedback and accessible status announcements.
- Tests for web routes, pagination validation, and GitHub API error handling.

## Quick start

Requires Python 3.10 or newer.

\`\`\`bash
git clone https://github.com/OmittedBus39123/DevMatch.git
cd DevMatch
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

pip install -r requirements.txt
python app.py
\`\`\`

Open http://127.0.0.1:5000 in your browser.

## Run tests

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

The tests mock GitHub network requests, so the test suite does not need to call GitHub.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | \`/api/issues?language=Python&topic=documentation&page=1&limit=20\` | Search a page of beginner-friendly issues |
| GET | \`/api/repository?name=owner/repository\` | Retrieve public repository details |

Issue search accepts \`page\` from 1 to 1000 and \`limit\` from 1 to 50. The response includes \`count\`, \`page\`, \`per_page\`, and \`has_more\` fields for pagination.

The current version uses GitHub's unauthenticated public REST API. GitHub applies rate limits to unauthenticated requests, so searches may temporarily stop working if the limit is reached. The app does not ask users to enter or store GitHub credentials.

## Troubleshooting

- **\`python\` is not found:** Install Python 3.10 or newer and make sure it is available on your command line. On some systems, use \`python3\` instead of \`python\`.
- **\`No module named flask\` or \`No module named requests\`:** Activate your virtual environment and run \`pip install -r requirements.txt\` from the project directory.
- **The address is already in use:** Another process may be using port 5000. Stop that process before starting DevMatch again, or change the port in \`app.py\`.
- **GitHub says the API rate limit was reached:** The app currently uses the unauthenticated public API. Wait before searching again; repeated refreshes will not reset the limit.
- **A repository cannot be found:** Check that the repository is public and that its name is entered as \`owner/repository\`.
- **Search returns no results:** Try removing a filter or using a broader topic. Search results depend on GitHub's current public issues and labels.

## How to contribute

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Check [open issues](https://github.com/OmittedBus39123/DevMatch/issues) before starting a large change.
3. Create a focused branch and make a small, testable improvement.
4. Run the test suite and open a pull request describing what changed and why.

## Project status

This is an early-stage community project. See [ROADMAP.md](ROADMAP.md) for possible future work. Features listed as planned are not implemented yet.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).

## Acknowledgements

DevMatch uses the public GitHub REST API. It is an independent project and is not affiliated with, sponsored by, or endorsed by GitHub.
