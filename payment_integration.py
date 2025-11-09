import os
import json
import logging
from typing import Dict, Any, List
from models import User, Ride
from utils import process_payment, send_notification

logger = logging.getLogger(__name__)

PAYMENT_DATA_FILE = 'data/payments.json'
os.makedirs(os.path.dirname(PAYMENT_DATA_FILE), exist_ok=True)

class PaymentIntegration:
    def __init__(self):
        self.payments = self.load_payments()

    def load_payments(self) -> Dict[str, Any]:
        """Load payment data from a JSON file."""
        if os.path.exists(PAYMENT_DATA_FILE):
            with open(PAYMENT_DATA_FILE, 'r') as file:
                return json.load(file)
        return {}

    def save_payments(self) -> None:
        """Save payment data to a JSON file."""
        with open(PAYMENT_DATA_FILE, 'w') as file:
            json.dump(self.payments, file, indent=4)

    def process_payment(self, user_id: str, ride_id: str, amount: float, payment_method: str) -> bool:
        """Process a payment for a ride."""
        try:
            payment_result = process_payment(user_id, amount, payment_method)
            if payment_result['status'] == 'success':
                self.record_payment(user_id, ride_id, amount)
                self.notify_user(user_id, ride_id, amount)
                return True
            else:
                logger.error(f"Payment failed for user {user_id}: {payment_result['message']}")
                return False
        except Exception as e:
            logger.exception("An error occurred while processing payment.")
            return False

    def record_payment(self, user_id: str, ride_id: str, amount: float) -> None:
        """Record a successful payment."""
        payment_id = f"{user_id}_{ride_id}"
        self.payments[payment_id] = {
            'user_id': user_id,
            'ride_id': ride_id,
            'amount': amount,
            'status': 'completed'
        }
        self.save_payments()

    def notify_user(self, user_id: str, ride_id: str, amount: float) -> None:
        """Send a payment confirmation notification to the user."""
        message = f"Your payment of ${amount:.2f} for ride {ride_id} has been successfully processed."
        send_notification(user_id, message)

    def get_payment_history(self, user_id: str) -> List[Dict[str, Any]]:
        """Retrieve payment history for a user."""
        return [
            payment for payment in self.payments.values() if payment['user_id'] == user_id
        ]

    def refund_payment(self, payment_id: str) -> bool:
        """Process a refund for a payment."""
        payment = self.payments.get(payment_id)
        if payment and payment['status'] == 'completed':
            try:
                # Simulate refund process
                payment['status'] = 'refunded'
                self.save_payments()
                logger.info(f"Refund processed for payment ID: {payment_id}")
                return True
            except Exception as e:
                logger.exception("An error occurred while processing refund.")
                return False
        logger.warning(f"Refund attempt for invalid payment ID: {payment_id}")
        return False

payment_integration = PaymentIntegration()