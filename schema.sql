CREATE TABLE IF NOT EXISTS mistakes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT NOT NULL,
    topic TEXT NOT NULL,
    question_text TEXT NOT NULL,
    wrong_answer TEXT NOT NULL,
    correct_answer TEXT NOT NULL,
    reasoning TEXT DEFAULT '',
    normalized_wrong_answer TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_mistakes_subject_topic
ON mistakes(subject, topic);

CREATE INDEX IF NOT EXISTS idx_mistakes_normalized
ON mistakes(normalized_wrong_answer);
