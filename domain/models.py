"""
Domain models for Batumi Realty Bot
Data classes representing core entities
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from enum import Enum


class ListingType(str, Enum):
    """Types of real estate listings"""
    RENT_RESIDENTIAL = "rent_res"
    SELL_RESIDENTIAL = "sell_res"
    RENT_COMMERCIAL = "rent_com"
    SELL_COMMERCIAL = "sell_com"


class ListingStatus(str, Enum):
    """Status of a listing"""
    ACTIVE = "active"
    RENTED = "rented"
    SOLD = "sold"
    ARCHIVED = "archived"


class ParticipantRole(str, Enum):
    """Role of a participant in a listing"""
    OWNER = "owner"
    AGENT = "agent"


@dataclass
class User:
    """User model"""
    id: Optional[int] = None
    tg_id: int = 0
    username: Optional[str] = None
    phone: Optional[str] = None
    language: str = "ru"
    last_intent: Optional[str] = None
    created_at: Optional[datetime] = None


@dataclass
class Listing:
    """Real estate listing model"""
    id: Optional[int] = None
    type: str = ListingType.RENT_RESIDENTIAL.value
    district: str = ""
    lat: Optional[float] = None
    lon: Optional[float] = None
    rooms: Optional[int] = None
    price: int = 0
    currency: str = "USD"
    area_m2: Optional[int] = None
    title: str = ""
    description: str = ""
    photos_json: str = "[]"  # JSON array of photo URLs or base64
    phone: str = ""
    status: str = ListingStatus.ACTIVE.value
    fingerprint: str = ""  # Unique hash for duplicate detection
    first_photo_hash: Optional[str] = None
    created_by_user_id: Optional[int] = None
    created_at: Optional[datetime] = None

    @property
    def photos(self) -> List[str]:
        """Get photos as a list"""
        import json
        try:
            return json.loads(self.photos_json)
        except (json.JSONDecodeError, TypeError):
            return []

    @photos.setter
    def photos(self, value: List[str]) -> None:
        """Set photos from a list"""
        import json
        self.photos_json = json.dumps(value)


@dataclass
class Participant:
    """
    Participant in a listing (co-listing support)
    Multiple agents/owners can be associated with one listing
    """
    id: Optional[int] = None
    listing_id: int = 0
    user_id: int = 0
    role: str = ParticipantRole.AGENT.value
    created_at: Optional[datetime] = None


@dataclass
class Favorite:
    """User's favorite listing"""
    id: Optional[int] = None
    user_id: int = 0
    listing_id: int = 0
    created_at: Optional[datetime] = None
