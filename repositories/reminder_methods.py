"""
Repository methods extension for reminder functionality
These methods should be added to ListingsRepository and UsersRepository classes
"""

# NOTE: This file documents the methods needed in the repositories.
# They should be added to repositories/listings_repo.py

# ===== ListingsRepository methods =====

def get_listings_needing_reminder(self, days_threshold: int = 30):
    """
    Get listings that need status reminder

    Criteria:
    - status = 'active'
    - (last_checked_at IS NULL AND created_at < NOW() - days_threshold)
       OR (last_checked_at < NOW() - days_threshold)

    Args:
        days_threshold: Days since last check before sending reminder

    Returns:
        List of Listing objects needing reminder
    """
    import sqlite3
    from datetime import datetime, timedelta

    conn = self.get_connection()
    cursor = conn.cursor()

    cutoff_date = datetime.now() - timedelta(days=days_threshold)

    try:
        cursor.execute("""
            SELECT * FROM listings
            WHERE status = 'active'
            AND (
                (last_checked_at IS NULL AND datetime(created_at) < datetime(?))
                OR datetime(last_checked_at) < datetime(?)
            )
            ORDER BY created_at DESC
        """, (cutoff_date.isoformat(), cutoff_date.isoformat()))

        rows = cursor.fetchall()
        return [self._row_to_listing(row) for row in rows]

    finally:
        conn.close()


def update_last_checked(self, listing_id: int) -> bool:
    """
    Update last_checked_at to current time

    Args:
        listing_id: Listing ID

    Returns:
        bool: True if updated successfully
    """
    import sqlite3
    from datetime import datetime

    conn = self.get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE listings
            SET last_checked_at = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), listing_id))

        updated = cursor.rowcount > 0
        conn.commit()

        if updated:
            self.logger.info(f"Updated last_checked_at for listing #{listing_id}")

        return updated

    finally:
        conn.close()


def get_last_reminder_sent(self, listing_id: int, user_id: int):
    """
    Get timestamp of last reminder sent for listing to user

    Args:
        listing_id: Listing ID
        user_id: User ID

    Returns:
        datetime or None if no reminder sent
    """
    import sqlite3
    from datetime import datetime

    conn = self.get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT sent_at FROM reminders
            WHERE listing_id = ? AND user_id = ?
            ORDER BY sent_at DESC
            LIMIT 1
        """, (listing_id, user_id))

        row = cursor.fetchone()
        if row and row['sent_at']:
            return datetime.fromisoformat(row['sent_at'])
        return None

    finally:
        conn.close()


def record_reminder_sent(self, listing_id: int, user_id: int):
    """
    Record that a reminder was sent

    Args:
        listing_id: Listing ID
        user_id: User ID
    """
    import sqlite3
    from datetime import datetime

    conn = self.get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO reminders (listing_id, user_id, sent_at)
            VALUES (?, ?, ?)
        """, (listing_id, user_id, datetime.now().isoformat()))

        conn.commit()
        self.logger.info(f"Recorded reminder sent for listing #{listing_id} to user #{user_id}")

    except sqlite3.IntegrityError:
        # If reminder already exists, update it
        cursor.execute("""
            UPDATE reminders
            SET sent_at = ?
            WHERE listing_id = ? AND user_id = ?
        """, (datetime.now().isoformat(), listing_id, user_id))
        conn.commit()

    finally:
        conn.close()


# ===== UsersRepository methods =====

def set_mute_reminders(self, tg_id: int, muted: bool) -> bool:
    """
    Set user's mute_reminders flag

    Args:
        tg_id: Telegram user ID
        muted: True to mute, False to unmute

    Returns:
        bool: True if updated successfully
    """
    import sqlite3

    conn = self.get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE users
            SET mute_reminders = ?
            WHERE tg_id = ?
        """, (1 if muted else 0, tg_id))

        updated = cursor.rowcount > 0
        conn.commit()

        if updated:
            self.logger.info(f"Set mute_reminders={muted} for user tg_id={tg_id}")

        return updated

    finally:
        conn.close()


# ===== Additional SQL for reminders table =====

REMINDERS_TABLE_SQL = """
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
"""
