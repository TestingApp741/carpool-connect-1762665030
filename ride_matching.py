import json
import os
import logging
from typing import List, Dict, Any
from models import RideRequest, User
from utils import Utility

logger = logging.getLogger(__name__)

class RideMatchingAlgorithm:
    """Algorithm for matching users based on location, destination, and preferred ride times."""

    def __init__(self, user_data: List[User], ride_requests: List[RideRequest]):
        self.user_data = user_data
        self.ride_requests = ride_requests

    def match_rides(self) -> List[Dict[str, Any]]:
        """Match users to rides based on their preferences."""
        matches = []
        for request in self.ride_requests:
            potential_matches = self.find_potential_matches(request)
            best_match = self.select_best_match(request, potential_matches)
            if best_match:
                matches.append({
                    'ride_request_id': request.id,
                    'matched_user_id': best_match.id,
                    'pickup_location': best_match.pickup_location,
                    'destination': best_match.destination,
                })
                logger.info(f"Matched Ride Request ID {request.id} with User ID {best_match.id}")
        return matches

    def find_potential_matches(self, request: RideRequest) -> List[User]:
        """Find users that could potentially match the ride request."""
        potential_matches = []
        for user in self.user_data:
            if self.is_compatible(user, request):
                potential_matches.append(user)
        return potential_matches

    def is_compatible(self, user: User, request: RideRequest) -> bool:
        """Check if a user is compatible with a ride request."""
        return (user.destination == request.destination and
                user.available_times.overlaps(request.preferred_times) and
                self.calculate_distance(user.pickup_location, request.pickup_location) < request.max_distance)

    def select_best_match(self, request: RideRequest, potential_matches: List[User]) -> User:
        """Select the best match from potential matches based on distance and time."""
        if not potential_matches:
            return None
        best_match = min(potential_matches, key=lambda user: self.calculate_distance(user.pickup_location, request.pickup_location))
        return best_match

    def calculate_distance(self, location1: str, location2: str) -> float:
        """Calculate the distance between two locations."""
        # Placeholder for actual distance calculation logic
        return abs(hash(location1) - hash(location2)) % 100  # Simplified distance calculation

def save_matches_to_file(matches: List[Dict[str, Any]], filename: str = 'matched_rides.json') -> None:
    """Save matched rides to a JSON file."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(matches, f, indent=4)
    logger.info(f"Saved matched rides to {filename}")

def load_ride_requests(filename: str) -> List[RideRequest]:
    """Load ride requests from a JSON file."""
    if not os.path.exists(filename):
        logger.error(f"File {filename} not found.")
        return []
    with open(filename, 'r') as f:
        data = json.load(f)
    return [RideRequest(**item) for item in data]

def load_users(filename: str) -> List[User]:
    """Load user data from a JSON file."""
    if not os.path.exists(filename):
        logger.error(f"File {filename} not found.")
        return []
    with open(filename, 'r') as f:
        data = json.load(f)
    return [User(**item) for item in data]