import sqlite3

conn = sqlite3.connect('projects.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    project_link TEXT,
    upvotes_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
''')

cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON projects(user_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_upvotes ON projects(upvotes_count)')

conn.commit()
conn.close()
print("✅ Database created successfully!")