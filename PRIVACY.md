# DevMatch Privacy Notes

This document describes the current development build, not a legal privacy policy.

## Information stored

When a contributor signs in with GitHub, DevMatch receives a public GitHub account identifier, username, avatar URL, and profile URL. The current community API can also store profile fields the contributor chooses to provide (display name, short bio, skills, and interests), saved GitHub issue metadata, followed repository names, discussion posts, and reports they submit.

## How it is used

This information supports account-backed bookmarks, contributor profiles, repository follows, community discussions, basic achievement progress, and aggregate DevMatch activity counts.

## Credentials

GitHub OAuth secrets and the Flask session signing key belong in private environment variables. DevMatch should not ask users to paste secrets into public issues or discussion posts. The OAuth access token is not intentionally stored in the browser session by the current sign-in flow.

## Retention and user controls

The current build does not yet provide self-service account deletion, data export, or a complete retention control panel. These are required before a broad public launch. Operators should protect the database file, restrict access, maintain backups securely, and define a deletion process.

## Deployment warning

SQLite is suitable for local development and a single-instance prototype. If the host uses an ephemeral filesystem, database content can be lost on restart. Production deployment should use a managed database with access controls, backups, and a documented retention policy.

## Contact and changes

This is an early project note and may change as the application evolves. It is not a substitute for a jurisdiction-specific legal review or a complete privacy policy.

## Community activity and optional assistance

Discussion replies and approved project links are public. DevMatch stores likes, developer follows, pending project submissions, in-app alerts and the last AI request time per user. Moderators can read reports and review pending submissions. Clearing notifications removes them from the account. GitHub statistics use public GitHub data.

Local checklists and profile matching run in the browser. If the operator enables OpenAI, a signed-in user can explicitly send an issue title and up to 500 characters of its description for guidance. The server requests no response storage (`store: false`). Provider abuse-monitoring retention may still apply. Avoid sending sensitive information.

## Discovery and audience counts

Remembering search filters is optional and stores them on this device until you uncheck the option or clear site data. Searches are sent to GitHub through DevMatch. Weekly picks run in the browser without email collection. A public profile URL shows the contributor's GitHub name, display name, bio, skills and interests.

DevMatch shows 30 days of public aggregate counts by UTC day, launch channel and action. This analytics table contains no IP address, account identifier, search text or referring URL. The browser uses session storage to count visits, manual searches, issue opens, saves, demo starts and feedback clicks once per tab. These are approximate counts. DevMatch skips tracking when Do Not Track or Global Privacy Control is enabled. Old totals are removed on the next recorded action. Hosting providers may keep separate request logs. Feedback opens a public GitHub issue draft. Do not include secrets or personal details.
