CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    done INTEGER DEFAULT 0,
    priority TEXT DEFAULT 'Medium',
    tag TEXT,
    due_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS archive (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT,
    done INTEGER,
    priority TEXT,
    tag TEXT,
    due_date DATE,
    created_at TIMESTAMP
);
