# DevMatch Roadmap

DevMatch is an open-source developer discovery and community platform for contributors at every experience level. Checked items are implemented in the current development branch; unchecked items are not yet shipped.

## Discovery foundation
- [x] Discover public GitHub issues labelled `good first issue` or `help wanted`.
- [x] Filter by programming language and keyword.
- [x] Paginate issue search results and show loading feedback.
- [x] Rank results with transparent, explainable relevance signals (not AI).
- [x] Explore public repository metadata.
- [x] Save issues in the current browser.
- [x] Add GitHub OAuth identity sign-in (requires administrator configuration).
- [x] Add account-backed saved issues and repository follows.
- [x] Add contributor profile editing and public profile API.
- [x] Add community discussion creation/listing and user reporting endpoints.
- [x] Add progress-based starter achievements and aggregate DevMatch activity metrics.
- [x] Add browser-level end-to-end tests and moderation administration UI.

## Matching and contribution tools
- [x] Provide explainable keyword relevance ranking.
- [x] Personalize matching using skills and interests.
- [ ] Add experience preferences.
- [x] Add project health signals and issue difficulty estimates with transparent explanations.
- [ ] Add an AI contribution assistant for summaries, codebase orientation, and contribution checklists.
- [x] Add a secure, rate-limited AI provider integration with explicit user consent.
- [ ] Let users organize followed repositories into named collections.

## Community
- [x] Add the first discussion and report APIs.
- [x] Add basic community guidelines and privacy documentation.
- [x] Add opt-in-by-use profile fields and activity-based starter achievements.
- [x] Add discussion replies, likes, notifications, follows and a moderation queue.
- [ ] Add blocking and appeals.
- [ ] Add opt-in leaderboards that reward helpful participation rather than raw activity.
- [ ] Add richer privacy-conscious analytics and anti-abuse controls.

## Production readiness
- [x] Add environment-configured GitHub OAuth.
- [x] Add CSRF checks to state-changing community API routes.
- [x] Add account data storage and schema initialization.
- [x] Support PostgreSQL and SQLite.
- [ ] Provision production hosting and verify recovery.
- [ ] Configure persistent hosting storage or managed database backups.
- [ ] Add security headers, API rate limiting, account deletion/export, and retention controls.
- [ ] Add end-to-end tests, accessibility review, and a documented moderation process.
- [x] Capture and publish an authentic dashboard screenshot.
- [ ] Deploy a public demo with secrets stored only in hosting environment settings.

## Important implementation notes
- OAuth requires `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, and a strong `SECRET_KEY`.
- Set `GITHUB_REDIRECT_URI` to the deployed `/auth/github/callback` URL.
- Set `DATABASE_PATH` to a persistent writable disk path. The default SQLite file is suitable for local development; ephemeral hosting filesystems can lose data on restart.
- Relevance ranking is heuristic, not an AI model. No AI provider key or model integration is included yet.
- Community discussion reporting is stored, but a moderator review interface and enforcement workflow are still required before opening discussions to a large public audience.

## Product principles
1. Make contribution opportunities understandable, not just searchable.
2. Explain why an issue is recommended; never present a score as a guarantee of fit.
3. Protect users' credentials and personal data.
4. Keep community features welcoming, accessible, and well moderated.
5. Build in the open and invite contributors to help shape priorities.
