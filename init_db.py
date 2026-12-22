
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "contextforge.db"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE IF NOT EXISTS developers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    project_id INTEGER,
    developer_id INTEGER,
    status TEXT,
    priority TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id),
    FOREIGN KEY(developer_id) REFERENCES developers(id)
);

INSERT OR IGNORE INTO developers VALUES
(1, 'Aarav', 'Backend Developer'),
(2, 'Ananya', 'AI Engineer'),
(3, 'Rohan', 'Frontend Developer'),
(4, 'Priya', 'DevOps Engineer');

INSERT OR IGNORE INTO projects VALUES
(1, 'AI Assistant', 'Active'),
(2, 'Analytics Dashboard', 'Active'),
(3, 'Cloud Platform', 'Completed');

INSERT OR IGNORE INTO tasks VALUES
(1, 'Build API endpoints', 1, 1, 'Completed', 'High'),
(2, 'Integrate LLM', 1, 2, 'In Progress', 'High'),
(3, 'Design dashboard', 2, 3, 'Pending', 'Medium'),
(4, 'Configure Docker', 3, 4, 'Completed', 'High'),
(5, 'Write unit tests', 1, 1, 'Pending', 'High'),
(6, 'Optimize AI responses', 1, 2, 'Pending', 'Medium'),
(7, 'Create charts', 2, 3, 'In Progress', 'Low'),
(8, 'Setup CI/CD', 2, 4, 'Pending', 'High');
""")

conn.commit()
conn.close()

print("ContextForge database created successfully!")
