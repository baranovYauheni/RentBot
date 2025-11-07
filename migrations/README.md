# Database Migrations

This directory contains SQL migration scripts for the Batumi Realty Bot database.

## How to Apply Migrations

1. Locate your SQLite database file (usually `bot.db` or similar)
2. Run the migration using sqlite3:
   ```bash
   sqlite3 bot.db < migrations/add_reminder_fields.sql
   ```

## Available Migrations

- **add_reminder_fields.sql** - Adds reminder functionality fields
  - `listings.last_checked_at` - Tracks when listing status was last verified
  - `users.mute_reminders` - Allows users to opt out of reminders
  - Index for efficient querying of listings needing reminders
