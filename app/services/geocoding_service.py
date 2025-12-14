from typing import Optional, Tuple
from decimal import Decimal
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import logging

logger = logging.getLogger(__name__)


class GeocodingService:
    def __init__(self):
        self.geolocator = Nominatim(user_agent="tele-ticketing-backend")

    def geocode_address(
        self, 
        city: Optional[str], 
        state: Optional[str], 
        postal_code: Optional[str]
    ) -> Optional[Tuple[Decimal, Decimal]]:
        """
        Geocode an address to get latitude and longitude
        Returns tuple of (latitude, longitude) or None if geocoding fails
        """
        if not city and not state and not postal_code:
            return None

        # Build address string
        address_parts = []
        if city:
            address_parts.append(city)
        if state:
            address_parts.append(state)
        if postal_code:
            address_parts.append(postal_code)
        
        address = ", ".join(address_parts)

        try:
            location = self.geolocator.geocode(address, timeout=10)
            if location:
                return (Decimal(str(location.latitude)), Decimal(str(location.longitude)))
            else:
                logger.warning(f"Could not geocode address: {address}")
                return None
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding error for address '{address}': {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during geocoding: {str(e)}")
            return None
