"""
Seed script for Batumi real estate test data
Generates 50-100 test listings with realistic Batumi data
"""

import random
import hashlib
import json
from datetime import datetime, timedelta

from domain.models import Listing, User, Participant, ListingType, ParticipantRole
from repositories.listings_repo import ListingsRepository, UsersRepository
from repositories.db import init_database, get_db_path
from core.logging import setup_logging, get_logger

logger = get_logger(__name__)


# Batumi districts
DISTRICTS = [
    "Old Boulevard",
    "New Boulevard",
    "Airport Area",
    "Center",
    "Seaside",
    "Chavchavadze Ave",
    "Rustaveli Ave",
]

# Base coordinates for Batumi (approximate center)
BATUMI_LAT = 41.65
BATUMI_LON = 41.64

# Sample photo placeholders (small colored PNG images in base64)
# These are 1x1 pixel PNGs in different colors
SAMPLE_PHOTOS = [
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",  # Red
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",  # Blue
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==",  # Green
]

# Sample titles and descriptions
RESIDENTIAL_TITLES = [
    "Modern apartment with sea view",
    "Cozy studio near the beach",
    "Spacious 2-bedroom apartment",
    "Luxury penthouse in center",
    "Renovated flat with balcony",
    "Family apartment near park",
    "Stylish loft in Old Batumi",
    "Comfortable room with terrace",
]

COMMERCIAL_TITLES = [
    "Office space in business center",
    "Retail shop on main street",
    "Restaurant location near beach",
    "Commercial space with parking",
    "Cafe spot in tourist area",
    "Office with sea view",
    "Shop in shopping mall",
    "Business premises downtown",
]

DESCRIPTIONS = [
    "Perfect location, newly renovated, all amenities included. Walking distance to the beach and city center.",
    "Great investment opportunity! High-quality finishes, modern design, excellent infrastructure nearby.",
    "Ideal for families or couples. Quiet neighborhood, close to schools, shops, and public transport.",
    "Premium property with stunning views. Fully furnished, ready to move in. Don't miss this chance!",
    "Excellent condition, bright and spacious. All utilities connected, secure building with parking.",
]


def generate_fingerprint(listing: Listing) -> str:
    """Generate unique fingerprint for duplicate detection"""
    content = f"{listing.type}|{listing.district}|{listing.price}|{listing.title}|{listing.phone}"
    return hashlib.md5(content.encode()).hexdigest()


def generate_photo_hash(photo_url: str) -> str:
    """Generate hash for first photo"""
    return hashlib.md5(photo_url.encode()).hexdigest()[:16]


def random_coordinate_offset() -> float:
    """Generate small random offset for coordinates"""
    return random.uniform(-0.05, 0.05)


def generate_phone() -> str:
    """Generate random Georgian phone number"""
    prefixes = ["555", "557", "558", "591", "592", "593", "595", "596", "597", "598", "599"]
    return f"+995{random.choice(prefixes)}{random.randint(100000, 999999)}"


def create_test_users(users_repo: UsersRepository, count: int = 20) -> list[int]:
    """
    Create test users

    Args:
        users_repo: Users repository
        count: Number of users to create

    Returns:
        List of user IDs
    """
    logger.info(f"Creating {count} test users...")
    user_ids = []

    for i in range(count):
        user = User(
            tg_id=1000000 + i,
            username=f"test_user_{i}",
            phone=generate_phone(),
            language="ru"
        )
        user_id = users_repo.create_user(user)
        user_ids.append(user_id)

    logger.info(f"Created {len(user_ids)} users")
    return user_ids


def create_listing_data(
    listing_type: str,
    district: str,
    user_id: int,
    is_commercial: bool = False
) -> Listing:
    """
    Create a listing with random data

    Args:
        listing_type: Type of listing
        district: District name
        user_id: Creator user ID
        is_commercial: Whether this is commercial property

    Returns:
        Listing object
    """
    # Generate coordinates near Batumi center
    lat = BATUMI_LAT + random_coordinate_offset()
    lon = BATUMI_LON + random_coordinate_offset()

    # Generate photos (1-3 random photos)
    num_photos = random.randint(1, 3)
    photos = random.sample(SAMPLE_PHOTOS, num_photos)

    # Choose title and description
    if is_commercial:
        title = random.choice(COMMERCIAL_TITLES)
        rooms = None
        area_m2 = random.randint(30, 200)
        price_base = random.randint(500, 3000)
    else:
        title = random.choice(RESIDENTIAL_TITLES)
        rooms = random.choice([1, 1, 2, 2, 3, 4])
        area_m2 = random.randint(30, 120)
        price_base = random.randint(300, 2000)

    description = random.choice(DESCRIPTIONS)

    # Create listing
    listing = Listing(
        type=listing_type,
        district=district,
        lat=lat,
        lon=lon,
        rooms=rooms,
        price=price_base,
        currency="USD",
        area_m2=area_m2,
        title=title,
        description=description,
        photos_json=json.dumps(photos),
        phone=generate_phone(),
        status="active",
        created_by_user_id=user_id
    )

    # Generate fingerprint
    listing.fingerprint = generate_fingerprint(listing)
    listing.first_photo_hash = generate_photo_hash(photos[0]) if photos else None

    return listing


def seed_database(num_listings: int = 75) -> None:
    """
    Seed database with test data

    Args:
        num_listings: Number of listings to create (default: 75)
    """
    logger.info("Starting database seeding...")

    # Initialize repositories
    users_repo = UsersRepository()
    listings_repo = ListingsRepository()

    # Create test users
    user_ids = create_test_users(users_repo, count=20)

    # Distribution of listing types
    listing_types = [
        ListingType.RENT_RESIDENTIAL.value,
        ListingType.SELL_RESIDENTIAL.value,
        ListingType.RENT_COMMERCIAL.value,
        ListingType.SELL_COMMERCIAL.value,
    ]

    # Create listings
    logger.info(f"Creating {num_listings} listings...")
    created_count = 0
    participants_count = 0

    for i in range(num_listings):
        # Random type and district
        listing_type = random.choice(listing_types)
        district = random.choice(DISTRICTS)
        is_commercial = "com" in listing_type

        # Random user as creator
        creator_id = random.choice(user_ids)

        # Create listing
        listing = create_listing_data(listing_type, district, creator_id, is_commercial)

        try:
            listing_id = listings_repo.create_listing(listing)
            created_count += 1

            # 30% chance to add co-participants (1-2 additional agents/owners)
            if random.random() < 0.3:
                num_participants = random.randint(1, 2)

                for _ in range(num_participants):
                    # Choose different user
                    participant_user_id = random.choice([uid for uid in user_ids if uid != creator_id])

                    participant = Participant(
                        listing_id=listing_id,
                        user_id=participant_user_id,
                        role=random.choice([ParticipantRole.AGENT.value, ParticipantRole.OWNER.value])
                    )

                    try:
                        listings_repo.add_participant(participant)
                        participants_count += 1
                    except Exception as e:
                        # Skip if participant already exists
                        logger.debug(f"Skipped duplicate participant: {e}")

        except Exception as e:
            logger.error(f"Failed to create listing #{i}: {e}")

    logger.info(f"✅ Database seeding completed!")
    logger.info(f"   Created {created_count} listings")
    logger.info(f"   Created {participants_count} participant relationships")
    logger.info(f"   Created {len(user_ids)} users")

    # Show statistics
    total_listings = listings_repo.count_listings()
    total_participants = listings_repo.count_participants()

    logger.info(f"\n📊 Database statistics:")
    logger.info(f"   Total listings: {total_listings}")
    logger.info(f"   Total participants: {total_participants}")
    logger.info(f"   Total users: {len(user_ids)}")

    # Show sample by type
    for lt in listing_types:
        count = len(listings_repo.get_listings_by_type(lt, limit=1000))
        logger.info(f"   {lt}: {count} listings")


def main() -> None:
    """Main entry point"""
    setup_logging("INFO")

    logger.info("Batumi Real Estate - Database Seed Script")
    logger.info("=" * 50)

    db_path = get_db_path()
    logger.info(f"Database: {db_path}")

    # Check if database exists
    import os
    if not os.path.exists(db_path):
        logger.error("Database not found! Run 'python -m repositories.db init' first.")
        return

    # Seed database
    seed_database(num_listings=75)

    logger.info("\n✅ Seeding completed successfully!")
    logger.info("You can now test queries or start the bot.")


if __name__ == "__main__":
    main()
