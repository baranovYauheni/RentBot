"""
Fingerprint calculation for listings deduplication
"""

import hashlib
from typing import Optional


def calculate_fingerprint(
    listing_type: str,
    district: str,
    rooms: Optional[int],
    price: float,
    area_m2: Optional[int],
    first_photo_hash: Optional[str],
    phone: str
) -> str:
    """
    Calculate fingerprint for listing to detect duplicates

    Formula: sha256(type|district|rooms|price|area_m2|first_photo_hash|phone)

    Args:
        listing_type: Type of listing (rent_res, sell_res, rent_com, sell_com)
        district: District name
        rooms: Number of rooms (can be None for commercial)
        price: Price in specified currency
        area_m2: Area in square meters (can be None)
        first_photo_hash: Hash of first photo (can be None)
        phone: Contact phone number

    Returns:
        SHA256 hexadecimal fingerprint string
    """
    # Normalize values to strings
    rooms_str = str(rooms) if rooms is not None else ""
    area_str = str(area_m2) if area_m2 is not None else ""
    photo_hash_str = first_photo_hash if first_photo_hash else ""
    price_str = str(int(price))  # Convert to int to avoid float precision issues

    # Create fingerprint string with | separator
    fingerprint_data = f"{listing_type}|{district}|{rooms_str}|{price_str}|{area_str}|{photo_hash_str}|{phone}"

    # Calculate SHA256
    fingerprint = hashlib.sha256(fingerprint_data.encode('utf-8')).hexdigest()

    return fingerprint


def calculate_photo_hash(photo_bytes: bytes) -> str:
    """
    Calculate SHA256 hash of photo bytes

    Args:
        photo_bytes: Photo file content as bytes

    Returns:
        SHA256 hexadecimal hash string
    """
    return hashlib.sha256(photo_bytes).hexdigest()
