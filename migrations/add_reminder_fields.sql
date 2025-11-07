-- Migration: Add fields for reminder functionality
-- Date: 2025-11-07
-- Description: Adds last_checked_at to listings, mute_reminders to users, and reminders table

-- Add last_checked_at column to listings table
-- This tracks when the listing status was last verified
ALTER TABLE listings ADD COLUMN last_checked_at TIMESTAMP DEFAULT NULL;

-- Add mute_reminders column to users table
-- This allows users to opt out of reminder notifications
ALTER TABLE users ADD COLUMN mute_reminders BOOLEAN DEFAULT 0;

-- Add index for efficient querying of listings needing reminders
CREATE INDEX IF NOT EXISTS idx_listings_reminder_check
ON listings(status, last_checked_at, created_at);

-- Create reminders table to track when reminders were sent
-- This prevents spamming users with too frequent reminders
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (listing_id) REFERENCES listings(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(listing_id, user_id)
);

CREATE INDEX IF NOT EXISTS idx_reminders_listing ON reminders(listing_id);
CREATE INDEX IF NOT EXISTS idx_reminders_user ON reminders(user_id);
