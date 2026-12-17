# Contributing to DevMatch

Thanks for considering a contribution. Beginners are welcome, and questions are encouraged.

## Before you start

- Search existing issues and pull requests to avoid duplicating work.
- For a substantial feature, open an issue first so the approach can be discussed.
- Be respectful, constructive, and patient with other contributors.

## Development setup

1. Install Python 3.10+.
2. Create and activate a virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Run the app with `python app.py`.
5. Run tests with `python -m unittest discover -s tests -v`.

## Pull request checklist

- [ ] The change has a clear, focused purpose.
- [ ] Tests pass locally; add tests for new behavior where practical.
- [ ] User-facing text and documentation are updated when needed.
- [ ] No API keys, passwords, or personal data are included.
- [ ] The pull request explains the problem and the solution.

## Code style

Prefer readable, straightforward Python and JavaScript. Keep functions focused, validate external input, handle API errors gracefully, and avoid adding dependencies without a clear reason.

## Reporting security issues

Do not publish secrets or sensitive vulnerability details in a public issue. Contact the repository owner privately through GitHub's security reporting options if enabled.
