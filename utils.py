import os
import json
import logging
from typing import Dict, Any
from payments import process_payment
from messaging import MessagingService

logger = logging.getLogger(__name__)

class Utility:
    """Utility class for shared functions in the carpool application."""

    @staticmethod
    def send_notification(user_id: str, message: str) -> bool:
        """Send a notification to the user.

        Args:
            user_id (str): The ID of the user to notify.
            message (str): The message to send.

        Returns:
            bool: True if notification was sent successfully, False otherwise.
        """
        try:
            messaging_service = MessagingService()
            messaging_service.send(user_id, message)
            logger.info(f"Notification sent to user {user_id}: {message}")
            return True
        except Exception as e:
            logger.error(f"Failed to send notification to user {user_id}: {e}")
            return False

    @staticmethod
    def process_payment_and_notify(user_id: str, amount: float) -> bool:
        """Process a payment and send a notification upon success.

        Args:
            user_id (str): The ID of the user making the payment.
            amount (float): The amount to process.

        Returns:
            bool: True if payment was successful and notification sent, False otherwise.
        """
        try:
            payment_success = process_payment(user_id, amount)
            if payment_success:
                message = f"Payment of ${amount:.2f} processed successfully."
                Utility.send_notification(user_id, message)
                return True
            else:
                logger.warning(f"Payment failed for user {user_id}.")
                return False
        except Exception as e:
            logger.error(f"Error processing payment for user {user_id}: {e}")
            return False

    @staticmethod
    def save_data_to_json(file_path: str, data: Dict[str, Any]) -> None:
        """Save data to a JSON file.

        Args:
            file_path (str): The path to the JSON file.
            data (Dict[str, Any]): The data to save.

        Raises:
            IOError: If the file cannot be written.
        """
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w') as json_file:
                json.dump(data, json_file, indent=4)
            logger.info(f"Data saved to {file_path}.")
        except IOError as e:
            logger.error(f"Failed to save data to {file_path}: {e}")
            raise

    @staticmethod
    def load_data_from_json(file_path: str) -> Dict[str, Any]:
        """Load data from a JSON file.

        Args:
            file_path (str): The path to the JSON file.

        Returns:
            Dict[str, Any]: The loaded data.

        Raises:
            IOError: If the file cannot be read.
            json.JSONDecodeError: If the file contains invalid JSON.
        """
        try:
            with open(file_path, 'r') as json_file:
                data = json.load(json_file)
            logger.info(f"Data loaded from {file_path}.")
            return data
        except (IOError, json.JSONDecodeError) as e:
            logger.error(f"Failed to load data from {file_path}: {e}")
            raise

    @staticmethod
    def validate_payment_data(user_id: str, amount: float) -> bool:
        """Validate payment data before processing.

        Args:
            user_id (str): The ID of the user making the payment.
            amount (float): The amount to process.

        Returns:
            bool: True if data is valid, False otherwise.
        """
        if not isinstance(user_id, str) or not user_id:
            logger.error("Invalid user ID.")
            return False
        if not isinstance(amount, (int, float)) or amount <= 0:
            logger.error("Invalid payment amount.")
            return False
        return True