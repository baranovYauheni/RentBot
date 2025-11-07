"""
Repository for managing real estate listings
Handles CRUD operations for listings, participants, and favorites
"""

import sqlite3
from typing import List, Optional, Tuple
from datetime import datetime

from domain.models import Listing, Participant, User
from repositories.db import get_connection
from core.logging import get_logger

logger = get_logger(__name__)


class ListingsRepository:
    """Repository for listings operations"""

    def create_listing(self, listing: Listing) -> int:
        """
        Create a new listing

        Args:
            listing: Listing object to create

        Returns:
            int: ID of created listing

        Raises:
            sqlite3.IntegrityError: If fingerprint already exists
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO listings (
                    type, district, lat, lon, rooms, price, currency,
                    area_m2, title, description, photos_json, phone,
                    status, fingerprint, first_photo_hash, created_by_user_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                listing.type, listing.district, listing.lat, listing.lon,
                listing.rooms, listing.price, listing.currency, listing.area_m2,
                listing.title, listing.description, listing.photos_json,
                listing.phone, listing.status, listing.fingerprint,
                listing.first_photo_hash, listing.created_by_user_id
            ))

            listing_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Created listing #{listing_id}: {listing.title}")

            return listing_id

        except sqlite3.IntegrityError as e:
            conn.rollback()
            logger.error(f"Failed to create listing: {e}")
            raise
        finally:
            conn.close()

    def add_participant(self, participant: Participant) -> int:
        """
        Add a participant to a listing

        Args:
            participant: Participant object

        Returns:
            int: ID of created participant

        Raises:
            sqlite3.IntegrityError: If participant already exists
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO participants (listing_id, user_id, role)
                VALUES (?, ?, ?)
            """, (participant.listing_id, participant.user_id, participant.role))

            participant_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added participant #{participant_id} to listing #{participant.listing_id}")

            return participant_id

        except sqlite3.IntegrityError as e:
            conn.rollback()
            logger.error(f"Failed to add participant: {e}")
            raise
        finally:
            conn.close()

    def get_listing_by_id(self, listing_id: int) -> Optional[Listing]:
        """
        Get listing by ID

        Args:
            listing_id: Listing ID

        Returns:
            Listing object or None if not found
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM listings WHERE id = ?", (listing_id,))
            row = cursor.fetchone()

            if row:
                return self._row_to_listing(row)
            return None

        finally:
            conn.close()

    def find_by_fingerprint(self, fingerprint: str) -> Optional[Listing]:
        """
        Find listing by fingerprint

        Args:
            fingerprint: Listing fingerprint hash

        Returns:
            Listing object or None if not found
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM listings WHERE fingerprint = ?", (fingerprint,))
            row = cursor.fetchone()

            if row:
                return self._row_to_listing(row)
            return None

        finally:
            conn.close()

    def get_listings_by_type(self, listing_type: str, limit: int = 100) -> List[Listing]:
        """
        Get listings by type

        Args:
            listing_type: Type of listing (rent_res, sell_res, etc.)
            limit: Maximum number of results

        Returns:
            List of Listing objects
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM listings
                WHERE type = ? AND status = 'active'
                ORDER BY created_at DESC
                LIMIT ?
            """, (listing_type, limit))

            rows = cursor.fetchall()
            return [self._row_to_listing(row) for row in rows]

        finally:
            conn.close()

    def count_listings(self) -> int:
        """
        Count total number of listings

        Returns:
            int: Total count of listings
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM listings")
            return cursor.fetchone()[0]

        finally:
            conn.close()

    def count_participants(self) -> int:
        """
        Count total number of participants

        Returns:
            int: Total count of participants
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM participants")
            return cursor.fetchone()[0]

        finally:
            conn.close()

    def update_listing_status(self, listing_id: int, status: str) -> bool:
        """
        Update listing status (for moderation)

        Args:
            listing_id: Listing ID
            status: New status ('active', 'rented', 'sold', 'archived')

        Returns:
            bool: True if updated, False if listing not found
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE listings
                SET status = ?
                WHERE id = ?
            """, (status, listing_id))

            updated = cursor.rowcount > 0
            conn.commit()

            if updated:
                logger.info(f"Updated listing #{listing_id} status to '{status}'")

            return updated

        finally:
            conn.close()

    def search_listings(
        self,
        intent: str,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        rooms: Optional[int] = None,
        district: Optional[str] = None,
        currency: Optional[str] = None,
        limit: int = 10,
        offset: int = 0
    ) -> List[Listing]:
        """
        Search listings with filters and deduplication
        Only returns listings that have at least one participant (contact)

        Args:
            intent: Intent type (rent_res, sell_res, rent_com, sell_com)
            price_min: Minimum price filter
            price_max: Maximum price filter
            rooms: Number of rooms filter (for residential only)
            district: District filter
            currency: Currency filter (USD, GEL)
            limit: Maximum number of results per page
            offset: Pagination offset

        Returns:
            List of unique Listing objects (deduplicated by fingerprint)
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Build dynamic query - only show listings with participants
            query = """
                SELECT DISTINCT l.* FROM listings l
                INNER JOIN participants p ON l.id = p.listing_id
                WHERE l.type = ? AND l.status = 'active'
            """
            params = [intent]

            if price_min is not None:
                query += " AND l.price >= ?"
                params.append(price_min)

            if price_max is not None:
                query += " AND l.price <= ?"
                params.append(price_max)

            if rooms is not None:
                query += " AND l.rooms = ?"
                params.append(rooms)

            if district:
                query += " AND l.district = ?"
                params.append(district)

            if currency:
                query += " AND l.currency = ?"
                params.append(currency)

            # Order by created_at DESC, then apply pagination
            query += " ORDER BY l.created_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [self._row_to_listing(row) for row in rows]

        finally:
            conn.close()

    def count_search_results(
        self,
        intent: str,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        rooms: Optional[int] = None,
        district: Optional[str] = None,
        currency: Optional[str] = None
    ) -> int:
        """
        Count total search results matching filters
        Only counts listings that have at least one participant (contact)

        Args:
            intent: Intent type
            price_min: Minimum price filter
            price_max: Maximum price filter
            rooms: Number of rooms filter
            district: District filter
            currency: Currency filter

        Returns:
            Total count of matching listings
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            query = """
                SELECT COUNT(DISTINCT l.id) FROM listings l
                INNER JOIN participants p ON l.id = p.listing_id
                WHERE l.type = ? AND l.status = 'active'
            """
            params = [intent]

            if price_min is not None:
                query += " AND l.price >= ?"
                params.append(price_min)

            if price_max is not None:
                query += " AND l.price <= ?"
                params.append(price_max)

            if rooms is not None:
                query += " AND l.rooms = ?"
                params.append(rooms)

            if district:
                query += " AND l.district = ?"
                params.append(district)

            if currency:
                query += " AND l.currency = ?"
                params.append(currency)

            cursor.execute(query, params)
            return cursor.fetchone()[0]

        finally:
            conn.close()

    def get_participants_by_listing(self, listing_id: int) -> List[Tuple[Participant, User]]:
        """
        Get all participants for a listing with user info

        Args:
            listing_id: Listing ID

        Returns:
            List of (Participant, User) tuples
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT p.*, u.*
                FROM participants p
                JOIN users u ON p.user_id = u.id
                WHERE p.listing_id = ?
                ORDER BY p.created_at
            """, (listing_id,))

            rows = cursor.fetchall()
            result = []

            for row in rows:
                participant = Participant(
                    id=row['id'],
                    listing_id=row['listing_id'],
                    user_id=row['user_id'],
                    role=row['role'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
                )

                user = User(
                    id=row['id'],
                    tg_id=row['tg_id'],
                    username=row['username'],
                    phone=row['phone'],
                    language=row['language']
                )

                result.append((participant, user))

            return result

        finally:
            conn.close()

    def is_user_participant(self, listing_id: int, user_id: int) -> bool:
        """
        Check if user is a participant of the listing

        Args:
            listing_id: Listing ID
            user_id: User ID (internal DB ID, not tg_id)

        Returns:
            True if user is participant, False otherwise
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 1 FROM participants
                WHERE listing_id = ? AND user_id = ?
            """, (listing_id, user_id))

            return cursor.fetchone() is not None

        finally:
            conn.close()

    @staticmethod
    def _row_to_listing(row: sqlite3.Row) -> Listing:
        """Convert database row to Listing object"""
        return Listing(
            id=row['id'],
            type=row['type'],
            district=row['district'],
            lat=row['lat'],
            lon=row['lon'],
            rooms=row['rooms'],
            price=row['price'],
            currency=row['currency'],
            area_m2=row['area_m2'],
            title=row['title'],
            description=row['description'],
            photos_json=row['photos_json'],
            phone=row['phone'],
            status=row['status'],
            fingerprint=row['fingerprint'],
            first_photo_hash=row['first_photo_hash'],
            created_by_user_id=row['created_by_user_id'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )


class FavoritesRepository:
    """Repository for favorites operations"""

    def add_to_favorites(self, user_id: int, listing_id: int) -> bool:
        """
        Add listing to user's favorites

        Args:
            user_id: User ID
            listing_id: Listing ID

        Returns:
            True if added, False if already exists
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT OR IGNORE INTO favorites (user_id, listing_id)
                VALUES (?, ?)
            """, (user_id, listing_id))

            added = cursor.rowcount > 0
            conn.commit()

            if added:
                logger.info(f"User #{user_id} added listing #{listing_id} to favorites")

            return added

        finally:
            conn.close()

    def remove_from_favorites(self, user_id: int, listing_id: int) -> bool:
        """
        Remove listing from user's favorites

        Args:
            user_id: User ID
            listing_id: Listing ID

        Returns:
            True if removed, False if didn't exist
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                DELETE FROM favorites
                WHERE user_id = ? AND listing_id = ?
            """, (user_id, listing_id))

            removed = cursor.rowcount > 0
            conn.commit()

            if removed:
                logger.info(f"User #{user_id} removed listing #{listing_id} from favorites")

            return removed

        finally:
            conn.close()

    def is_in_favorites(self, user_id: int, listing_id: int) -> bool:
        """Check if listing is in user's favorites"""
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 1 FROM favorites
                WHERE user_id = ? AND listing_id = ?
            """, (user_id, listing_id))

            return cursor.fetchone() is not None

        finally:
            conn.close()

    def get_user_favorites(self, user_id: int) -> List[Listing]:
        """
        Get all favorite listings for a user

        Args:
            user_id: User ID

        Returns:
            List of Listing objects
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT l.* FROM listings l
                INNER JOIN favorites f ON l.id = f.listing_id
                WHERE f.user_id = ?
                ORDER BY f.created_at DESC
            """, (user_id,))

            rows = cursor.fetchall()
            return [ListingsRepository._row_to_listing(row) for row in rows]

        finally:
            conn.close()


class UsersRepository:
    """Repository for users operations"""

    def create_user(self, user: User) -> int:
        """
        Create or get existing user by telegram ID

        Args:
            user: User object

        Returns:
            int: User ID
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Try to insert
            cursor.execute("""
                INSERT OR IGNORE INTO users (tg_id, username, phone, language, last_intent)
                VALUES (?, ?, ?, ?, ?)
            """, (user.tg_id, user.username, user.phone, user.language, user.last_intent))

            # Get user ID
            cursor.execute("SELECT id FROM users WHERE tg_id = ?", (user.tg_id,))
            user_id = cursor.fetchone()[0]

            conn.commit()
            return user_id

        finally:
            conn.close()

    def get_user_by_tg_id(self, tg_id: int) -> Optional[User]:
        """Get user by Telegram ID"""
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
            row = cursor.fetchone()

            if row:
                return User(
                    id=row['id'],
                    tg_id=row['tg_id'],
                    username=row['username'],
                    phone=row['phone'],
                    language=row['language'],
                    last_intent=row['last_intent'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
                )
            return None

        finally:
            conn.close()

    def update_user_intent(self, tg_id: int, intent: str) -> None:
        """
        Update user's last intent

        Args:
            tg_id: Telegram user ID
            intent: Intent to save (e.g., 'rent_res', 'sell_com')
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE users
                SET last_intent = ?
                WHERE tg_id = ?
            """, (intent, tg_id))

            conn.commit()
            logger.info(f"Updated intent for user {tg_id}: {intent}")

        finally:
            conn.close()

    def update_user_language(self, tg_id: int, language: str) -> None:
        """
        Update user's language preference

        Args:
            tg_id: Telegram user ID
            language: Language code (e.g., 'ru', 'en')
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE users
                SET language = ?
                WHERE tg_id = ?
            """, (language, tg_id))

            conn.commit()
            logger.info(f"Updated language for user {tg_id}: {language}")

        finally:
            conn.close()

    def count_users(self) -> int:
        """
        Count total number of users

        Returns:
            int: Total count of users
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM users")
            return cursor.fetchone()[0]

        finally:
            conn.close()
