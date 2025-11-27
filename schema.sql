PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS score_events;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS group_members;
DROP TABLE IF EXISTS groups;
DROP TABLE IF EXISTS athletes;
DROP TABLE IF EXISTS alembic_version;

-- Athletes
CREATE TABLE athletes (
    id INTEGER PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    dob DATE,
    weight_kg FLOAT NOT NULL,
    sport VARCHAR(50) NOT NULL,
    level VARCHAR(50),
    waiver_signed BOOLEAN DEFAULT 0,
    photo_path VARCHAR(255),
    club VARCHAR(120),
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Groups
CREATE TABLE groups (
    id INTEGER PRIMARY KEY,
    sport VARCHAR(50) NOT NULL,
    label VARCHAR(120) NOT NULL,
    comp_type VARCHAR(20) NOT NULL
);

-- Group members
CREATE TABLE group_members (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL,
    athlete_id INTEGER NOT NULL,
    position INTEGER,
    FOREIGN KEY (group_id) REFERENCES groups(id),
    FOREIGN KEY (athlete_id) REFERENCES athletes(id)
);

-- Matches
CREATE TABLE matches (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL,
    round_name VARCHAR(50) NOT NULL,
    athlete_red_id INTEGER,
    athlete_blue_id INTEGER,
    status VARCHAR(20) NOT NULL,
    winner_id INTEGER,
    order_index INTEGER,
    match_number INTEGER,
    phase_level VARCHAR(50),
    red_score INTEGER DEFAULT 0,
    blue_score INTEGER DEFAULT 0,
    FOREIGN KEY (group_id) REFERENCES groups(id),
    FOREIGN KEY (athlete_red_id) REFERENCES athletes(id),
    FOREIGN KEY (athlete_blue_id) REFERENCES athletes(id),
    FOREIGN KEY (winner_id) REFERENCES athletes(id)
);

-- Score events
CREATE TABLE score_events (
    id INTEGER PRIMARY KEY,
    match_id INTEGER NOT NULL,
    athlete_id INTEGER NOT NULL,
    points INTEGER DEFAULT 0,
    foul INTEGER DEFAULT 0,
    phase VARCHAR(50),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(id),
    FOREIGN KEY (athlete_id) REFERENCES athletes(id)
);

-- Results
CREATE TABLE results (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL,
    athlete_id INTEGER NOT NULL,
    rank INTEGER NOT NULL,
    medal VARCHAR(20),
    wins INTEGER DEFAULT 0,
    losses INTEGER DEFAULT 0,
    matches INTEGER DEFAULT 0,
    points INTEGER DEFAULT 0,
    FOREIGN KEY (group_id) REFERENCES groups(id),
    FOREIGN KEY (athlete_id) REFERENCES athletes(id)
);

-- Alembic version stamp
CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL);
INSERT INTO alembic_version (version_num) VALUES ('318a38f45832');
