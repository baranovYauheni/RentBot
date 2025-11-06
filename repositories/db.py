"""
Database initialization and migration management
Handles SQLite database setup and schema creation
"""

import sqlite3
import sys
import os
from pathlib import Path
from typing import Optional

from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)


# SQL Schema for all tables
SCHEMA_SQL = """
-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    phone TEXT,
    language TEXT DEFAULT 'ru',
    last_intent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_tg_id ON users(tg_id);

-- Listings table
CREATE TABLE IF NOT EXISTS listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('rent_res', 'sell_res', 'rent_com', 'sell_com')),
    district TEXT NOT NULL,
    lat REAL,
    lon REAL,
    rooms INTEGER,
    price INTEGER NOT NULL,
    currency TEXT DEFAULT 'USD',
    area_m2 INTEGER,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    photos_json TEXT DEFAULT '[]',
    phone TEXT NOT NULL,
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'rented', 'sold', 'archived')),
    fingerprint TEXT UNIQUE NOT NULL,
    first_photo_hash TEXT,
    created_by_user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_listings_type ON listings(type);
CREATE INDEX IF NOT EXISTS idx_listings_district ON listings(district);
CREATE INDEX IF NOT EXISTS idx_listings_status ON listings(status);
CREATE INDEX IF NOT EXISTS idx_listings_fingerprint ON listings(fingerprint);
CREATE INDEX IF NOT EXISTS idx_listings_created_by ON listings(created_by_user_id);

-- Participants table (co-listing support)
CREATE TABLE IF NOT EXISTS participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    role TEXT DEFAULT 'agent' CHECK(role IN ('owner', 'agent')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (listing_id) REFERENCES listings(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(listing_id, user_id)
);

CREATE INDEX IF NOT EXISTS idx_participants_listing ON participants(listing_id);
CREATE INDEX IF NOT EXISTS idx_participants_user ON participants(user_id);

-- Favorites table
CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    listing_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (listing_id) REFERENCES listings(id) ON DELETE CASCADE,
    UNIQUE(user_id, listing_id)
);

CREATE INDEX IF NOT EXISTS idx_favorites_user ON favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_listing ON favorites(listing_id);
"""


def get_db_path() -> str:
    """
    Get database file path from config

    Returns:
        str: Absolute path to database file
    """
    # Parse DB_URL to extract file path
    db_url = config.DB_URL
    if db_url.startswith("sqlite:///"):
        db_path = db_url.replace("sqlite:///", "")
        # Handle relative paths
        if db_path.startswith("./"):
            db_path = db_path[2:]
        return os.path.abspath(db_path)
    else:
        raise ValueError(f"Unsupported DB_URL format: {db_url}")


def ensure_db_directory() -> None:
    """Create database directory if it doesn't exist"""
    db_path = get_db_path()
    db_dir = os.path.dirname(db_path)

    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        logger.info(f"Created database directory: {db_dir}")


def init_database(db_path: Optional[str] = None) -> None:
    """
    Initialize database and create all tables

    Args:
        db_path: Optional path to database file (uses config if not provided)
    """
    if db_path is None:
        ensure_db_directory()
        db_path = get_db_path()

    logger.info(f"Initializing database at: {db_path}")

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON")

        # Execute schema
        cursor.executescript(SCHEMA_SQL)

        conn.commit()
        logger.info("Database schema created successfully")

        # Verify tables
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            ORDER BY name
        """)
        tables = [row[0] for row in cursor.fetchall()]
        logger.info(f"Created tables: {', '.join(tables)}")

        conn.close()
        logger.info("Database initialization completed")

    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def get_connection() -> sqlite3.Connection:
    """
    Get a database connection

    Returns:
        sqlite3.Connection: Database connection with row factory
    """
    db_path = get_db_path()

    if not os.path.exists(db_path):
        logger.warning(f"Database does not exist at {db_path}. Run 'python -m repositories.db init' first.")
        raise FileNotFoundError(f"Database not found: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign keys

    return conn


def drop_all_tables(db_path: Optional[str] = None) -> None:
    """
    Drop all tables (use with caution!)

    Args:
        db_path: Optional path to database file
    """
    if db_path is None:
        db_path = get_db_path()

    logger.warning(f"Dropping all tables from: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    # Drop each table
    for table in tables:
        table_name = table[0]
        if table_name != 'sqlite_sequence':
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            logger.info(f"Dropped table: {table_name}")

    conn.commit()
    conn.close()
    logger.info("All tables dropped")


def main() -> None:
    """
    CLI entry point for database management

    Usage:
        python -m repositories.db init       # Initialize database
        python -m repositories.db drop       # Drop all tables
    """
    from core.logging import setup_logging
    setup_logging("INFO")

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python -m repositories.db init    # Initialize database")
        print("  python -m repositories.db drop    # Drop all tables (caution!)")
        sys.exit(1)

    command = sys.argv[1]

    if command == "init":
        init_database()
        print(f"✅ Database initialized at: {get_db_path()}")
    elif command == "drop":
        confirm = input("⚠️  This will delete all data. Type 'yes' to confirm: ")
        if confirm.lower() == 'yes':
            drop_all_tables()
            print("✅ All tables dropped")
        else:
            print("Cancelled")
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
