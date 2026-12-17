
        CREATE TABLE IF NOT EXISTS users (
            github_id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            avatar_url TEXT,
            github_url TEXT,
            display_name TEXT NOT NULL DEFAULT '',
            bio TEXT NOT NULL DEFAULT '',
            skills TEXT NOT NULL DEFAULT '',
            interests TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS bookmarks (
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            issue_id TEXT NOT NULL,
            issue_url TEXT NOT NULL,
            title TEXT NOT NULL,
            repository TEXT NOT NULL DEFAULT '',
            payload TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            PRIMARY KEY (github_id, issue_id)
        );
        CREATE TABLE IF NOT EXISTS follows (
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            repository TEXT NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (github_id, repository)
        );
        CREATE TABLE IF NOT EXISTS discussions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            username TEXT NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            topic TEXT NOT NULL DEFAULT 'General',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS discussion_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            discussion_id INTEGER NOT NULL REFERENCES discussions(id) ON DELETE CASCADE,
            reporter_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            reason TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(discussion_id, reporter_id)
        );

CREATE TABLE IF NOT EXISTS replies (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 thread INTEGER NOT NULL REFERENCES discussions(id) ON DELETE CASCADE,
 author INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 body TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reactions (
 thread INTEGER NOT NULL REFERENCES discussions(id) ON DELETE CASCADE,
 author INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 PRIMARY KEY(thread, author)
);
CREATE TABLE IF NOT EXISTS subscriptions (
 follower INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 target INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 PRIMARY KEY(follower,target)
);
CREATE TABLE IF NOT EXISTS projects (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 repository TEXT UNIQUE NOT NULL,
 author INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 status TEXT NOT NULL DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS alerts (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 recipient INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
 message TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS guide_limits (
 author INTEGER PRIMARY KEY REFERENCES users(github_id) ON DELETE CASCADE,
 window_start TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audience (
    day TEXT NOT NULL,
    channel TEXT NOT NULL,
    event TEXT NOT NULL,
    hits INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY(day, channel, event)
);
