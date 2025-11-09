import json
import logging
from datetime import datetime
from typing import Dict, Any, List
from models import UserInteraction, RideStatistics
from utils import Utility

logger = logging.getLogger(__name__)

class AnalyticsService:
    def __init__(self, storage_path: str = 'data/analytics.json'):
        self.storage_path = storage_path
        self.data = self.load_data()

    def load_data(self) -> Dict[str, Any]:
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                logger.info("Analytics data loaded successfully.")
                return data
        except FileNotFoundError:
            logger.warning("Analytics data file not found. Initializing empty data.")
            return {"user_engagement_metrics": [], "ride_performance_reports": []}
        except json.JSONDecodeError:
            logger.error("Error decoding JSON data. Initializing empty data.")
            return {"user_engagement_metrics": [], "ride_performance_reports": []}

    def save_data(self) -> None:
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.data, f, indent=4)
                logger.info("Analytics data saved successfully.")
        except Exception as e:
            logger.error(f"Error saving analytics data: {e}")

    def track_user_interaction(self, user_id: str, action: str) -> None:
        timestamp = datetime.now().isoformat()
        interaction = {
            "user_id": user_id,
            "action": action,
            "timestamp": timestamp
        }
        self.data["user_engagement_metrics"].append(interaction)
        self.save_data()
        logger.info(f"Tracked user interaction: {interaction}")

    def track_ride_statistics(self, ride_id: str, user_ids: List[str], duration: float, distance: float) -> None:
        timestamp = datetime.now().isoformat()
        ride_stat = {
            "ride_id": ride_id,
            "user_ids": user_ids,
            "duration": duration,
            "distance": distance,
            "timestamp": timestamp
        }
        self.data["ride_performance_reports"].append(ride_stat)
        self.save_data()
        logger.info(f"Tracked ride statistics: {ride_stat}")

    def get_user_engagement_metrics(self) -> List[Dict[str, Any]]:
        logger.info("Retrieved user engagement metrics.")
        return self.data["user_engagement_metrics"]

    def get_ride_performance_reports(self) -> List[Dict[str, Any]]:
        logger.info("Retrieved ride performance reports.")
        return self.data["ride_performance_reports"]

    def clear_data(self) -> None:
        self.data = {"user_engagement_metrics": [], "ride_performance_reports": []}
        self.save_data()
        logger.info("Cleared all analytics data.")

# Example usage
if __name__ == "__main__":
    analytics_service = AnalyticsService()
    analytics_service.track_user_interaction("user_123", "ride_requested")
    analytics_service.track_ride_statistics("ride_456", ["user_123", "user_789"], 30.5, 15.2)