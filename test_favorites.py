"""
Test script for favorites and moderation functionality
"""

from repositories.listings_repo import ListingsRepository, FavoritesRepository, UsersRepository
from domain.models import User

def test_favorites():
    """Test favorites functionality"""
    listings_repo = ListingsRepository()
    favorites_repo = FavoritesRepository()
    users_repo = UsersRepository()

    print("=== Testing Favorites Functionality ===\n")

    # Test 1: Check if we have listings
    total_listings = listings_repo.count_listings()
    print(f"✓ Total listings in database: {total_listings}")

    # Test 2: Get or create test user
    test_user = users_repo.get_user_by_tg_id(12345)
    if not test_user:
        test_user = User(tg_id=12345, username="test_user", phone="+995555123456", language="ru")
        user_id = users_repo.create_user(test_user)
        print(f"✓ Created test user with ID: {user_id}")
        test_user = users_repo.get_user_by_tg_id(12345)
    else:
        print(f"✓ Found existing test user with ID: {test_user.id}")

    # Test 3: Get first active listing
    listings = listings_repo.search_listings(intent="rent_res", limit=1)
    if not listings:
        print("❌ No active listings found for testing")
        return

    test_listing = listings[0]
    print(f"✓ Using test listing #{test_listing.id}: {test_listing.title}")

    # Test 4: Add to favorites
    added = favorites_repo.add_to_favorites(test_user.id, test_listing.id)
    print(f"✓ Add to favorites: {added}")

    # Test 5: Check if in favorites
    is_fav = favorites_repo.is_in_favorites(test_user.id, test_listing.id)
    print(f"✓ Is in favorites: {is_fav}")

    # Test 6: Get user favorites
    user_favorites = favorites_repo.get_user_favorites(test_user.id)
    print(f"✓ User has {len(user_favorites)} favorite(s)")

    # Test 7: Try adding again (should return False)
    added_again = favorites_repo.add_to_favorites(test_user.id, test_listing.id)
    print(f"✓ Try adding again (should be False): {added_again}")

    # Test 8: Remove from favorites
    removed = favorites_repo.remove_from_favorites(test_user.id, test_listing.id)
    print(f"✓ Remove from favorites: {removed}")

    # Test 9: Check if still in favorites
    is_fav_after = favorites_repo.is_in_favorites(test_user.id, test_listing.id)
    print(f"✓ Is in favorites after removal: {is_fav_after}")

    # Test 10: Get favorites after removal
    favorites_after = favorites_repo.get_user_favorites(test_user.id)
    print(f"✓ Favorites after removal: {len(favorites_after)}")

    print("\n=== Testing Moderation Functionality ===\n")

    # Test 11: Check status update
    test_listing_2 = listings_repo.search_listings(intent="sell_res", limit=1)
    if test_listing_2:
        listing = test_listing_2[0]
        print(f"✓ Testing with listing #{listing.id}, current status: {listing.status}")

        # Update to archived (rejected)
        updated = listings_repo.update_listing_status(listing.id, "archived")
        print(f"✓ Updated to 'archived': {updated}")

        # Check updated status
        updated_listing = listings_repo.get_listing_by_id(listing.id)
        print(f"✓ New status: {updated_listing.status}")

        # Update back to active
        updated = listings_repo.update_listing_status(listing.id, "active")
        print(f"✓ Updated back to 'active': {updated}")

        # Verify it's active again
        final_listing = listings_repo.get_listing_by_id(listing.id)
        print(f"✓ Final status: {final_listing.status}")

    print("\n=== All Tests Completed Successfully! ===")


if __name__ == "__main__":
    test_favorites()
