import json
import os
import logging
from typing import List, Dict, Any
from datetime import datetime
from models import Campaign, User
from utils import send_notification, load_json, save_json

logger = logging.getLogger(__name__)

class MarketingUserAcquisition:
    """Handles marketing strategies and user acquisition techniques."""

    def __init__(self, data_file: str = 'campaign_data.json'):
        self.data_file = data_file
        self.campaigns = self.load_campaigns()

    def load_campaigns(self) -> List[Dict[str, Any]]:
        """Load existing marketing campaigns from a JSON file."""
        if not os.path.exists(self.data_file):
            logger.info("Campaign data file not found. Creating a new one.")
            self.save_campaigns([])  # Create an empty file if it doesn't exist
            return []

        return load_json(self.data_file)

    def save_campaigns(self, campaigns: List[Dict[str, Any]]) -> None:
        """Save marketing campaigns to a JSON file."""
        with open(self.data_file, 'w') as f:
            json.dump(campaigns, f, indent=4)

    def create_campaign(self, name: str, strategy: str, target_audience: List[str]) -> None:
        """Create a new marketing campaign."""
        campaign = {
            "name": name,
            "strategy": strategy,
            "target_audience": target_audience,
            "created_at": datetime.now().isoformat(),
            "metrics": {
                "impressions": 0,
                "clicks": 0,
                "conversions": 0
            }
        }
        self.campaigns.append(campaign)
        self.save_campaigns(self.campaigns)
        logger.info(f"Campaign '{name}' created successfully.")

    def track_campaign_metrics(self, campaign_name: str, impressions: int, clicks: int, conversions: int) -> None:
        """Track metrics for a specific campaign."""
        for campaign in self.campaigns:
            if campaign['name'] == campaign_name:
                campaign['metrics']['impressions'] += impressions
                campaign['metrics']['clicks'] += clicks
                campaign['metrics']['conversions'] += conversions
                self.save_campaigns(self.campaigns)
                logger.info(f"Metrics updated for campaign '{campaign_name}'.")
                return
        logger.warning(f"Campaign '{campaign_name}' not found.")

    def get_campaign_metrics(self, campaign_name: str) -> Dict[str, Any]:
        """Retrieve metrics for a specific campaign."""
        for campaign in self.campaigns:
            if campaign['name'] == campaign_name:
                return campaign['metrics']
        logger.warning(f"Campaign '{campaign_name}' not found.")
        return {}

    def run_social_media_campaign(self, platform: str, content: str, target_audience: List[str]) -> None:
        """Run a social media campaign."""
        logger.info(f"Running campaign on {platform} targeting {target_audience}.")
        # Simulate sending notifications to users in the target audience
        for user in User.get_users_by_demographics(target_audience):
            send_notification(user.id, content)
        logger.info("Social media campaign executed successfully.")

    def run_referral_program(self, referrer_id: str, new_user_id: str) -> None:
        """Implement a referral program."""
        logger.info(f"Processing referral from user {referrer_id} for new user {new_user_id}.")
        # Logic to reward the referrer and register the new user
        # This could involve updating user records and sending notifications
        # For simplicity, we will log the action
        logger.info(f"User {referrer_id} referred user {new_user_id}.")

    def run_partnership_campaign(self, partner_name: str, offer_details: str) -> None:
        """Run a partnership campaign with local businesses."""
        logger.info(f"Initiating partnership campaign with {partner_name}.")
        # Logic to create and manage partnerships
        # This could involve sending promotional materials or notifications
        logger.info(f"Partnership campaign with {partner_name} launched with offer: {offer_details}.")

    def get_all_campaigns(self) -> List[Dict[str, Any]]:
        """Retrieve all campaigns."""
        return self.campaigns

    def __del__(self):
        logger.info("MarketingUserAcquisition instance is being deleted.")