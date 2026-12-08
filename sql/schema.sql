-- PostgreSQL reference schema. Store event timestamps in UTC.
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    signup_date DATE NOT NULL,
    platform TEXT NOT NULL CHECK (platform IN ('ios', 'android', 'web')),
    is_creator BOOLEAN NOT NULL DEFAULT FALSE,
    region TEXT NOT NULL
);
CREATE TABLE events (
    event_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(user_id),
    event_time TIMESTAMPTZ NOT NULL,
    event_name TEXT NOT NULL,
    properties JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX idx_events_time_name ON events(event_time, event_name);
CREATE INDEX idx_events_user_time ON events(user_id, event_time);
