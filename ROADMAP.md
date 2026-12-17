# DevMatch Roadmap

DevMatch is evolving from an issue finder into a community platform for developers at every experience level. This roadmap is directional; checked items are implemented, and unchecked items are planned.

## Foundation
- [x] Discover public GitHub issues labelled `good first issue` or `help wanted`.
- [x] Filter by programming language and keyword.
- [x] Paginate issue search results.
- [x] Show loading feedback and accessible status announcements.
- [x] Rank the current result page with transparent, explainable relevance signals.
- [x] Save and remove bookmarked issues in the current browser.
- [x] Explore public repository metadata.
- [ ] Add automated browser tests and continuous integration.

## Accounts and identity
- [ ] Add secure account registration, login, logout, and password reset.
- [ ] Add optional GitHub OAuth for verified GitHub identity.
- [ ] Create public contributor profiles with skills, interests, and contribution links.
- [ ] Sync saved issues across devices for signed-in users.

## Discovery and contribution tools
- [ ] Add personalized matching based on profile skills, languages, topics, and experience preferences.
- [ ] Add issue difficulty and project health signals with clear explanations.
- [ ] Add an optional AI contribution assistant for issue summaries and contribution checklists.
- [ ] Let users follow repositories and maintain project collections.

## Community
- [ ] Add project discussions with moderation, reporting, and community guidelines.
- [ ] Add contributor achievements and transparent contribution milestones.
- [ ] Add opt-in leaderboards that reward helpful participation rather than raw activity alone.
- [ ] Add project and community analytics with privacy-conscious aggregation.

## Public launch
- [ ] Add a production database and schema migrations.
- [ ] Configure security headers, CSRF protection, rate limiting, and account protections.
- [ ] Add production WSGI deployment configuration and health checks.
- [ ] Deploy a public demo with secrets stored only in the hosting provider's environment.
- [ ] Publish support, privacy, and community moderation policies.

## Product principles
1. Make contribution opportunities understandable, not just searchable.
2. Explain why an issue is recommended; never present a score as a guarantee of fit.
3. Protect users' credentials and personal data.
4. Keep community features welcoming, accessible, and well moderated.
5. Build in public and invite contributors to help shape priorities.
