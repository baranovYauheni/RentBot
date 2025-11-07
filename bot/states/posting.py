"""
FSM States for posting new listings
"""

from aiogram.fsm.state import State, StatesGroup


class PostingStates(StatesGroup):
    """States for posting a new listing flow"""

    # Choose listing type
    choosing_type = State()

    # Choose district
    choosing_district = State()

    # Optional: enter coordinates
    entering_coordinates = State()

    # Enter number of rooms (for residential only)
    entering_rooms = State()

    # Enter price and currency
    entering_price = State()

    # Enter area in m²
    entering_area = State()

    # Enter title
    entering_title = State()

    # Enter description
    entering_description = State()

    # Enter phone
    entering_phone = State()

    # Upload photos (1-3)
    uploading_photos = State()

    # Confirm and publish
    confirming = State()
