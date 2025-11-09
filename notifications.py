import os
import json
import logging
from flask import Blueprint, jsonify, request
from utils import send_notification
from models import User, Ride
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Create a blueprint for notifications
notifications_bp = Blueprint('notifications', __name__)

# Directory for storing notifications
NOTIFICATIONS_DIR = 'notifications_data'

# Ensure the notifications directory exists
os.makedirs(NOTIFICATIONS_DIR, exist_ok=True)

def load_user_preferences(user_id):
    """Load user notification preferences from a JSON file."""
    try:
        with open(os.path.join(NOTIFICATIONS_DIR, f'{user_id}_preferences.json'), 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"No preferences found for user {user_id}. Using default settings.")
        return {"push_notifications": True}

def save_user_preferences(user_id, preferences):
    """Save user notification preferences to a JSON file."""
    with open(os.path.join(NOTIFICATIONS_DIR, f'{user_id}_preferences.json'), 'w') as f:
        json.dump(preferences, f)

def send_push_notification(user_id, message):
    """Send a push notification to the user."""
    preferences = load_user_preferences(user_id)
    if preferences.get("push_notifications", True):
        try:
            send_notification(user_id, message)
            logger.info(f"Notification sent to user {user_id}: {message}")
        except Exception as e:
            logger.error(f"Failed to send notification to user {user_id}: {e}")

@notifications_bp.route('/notify/ride_confirmation', methods=['POST'])
def notify_ride_confirmation():
    """Notify user of ride confirmation."""
    data = request.json
    user_id = data.get('user_id')
    ride_id = data.get('ride_id')

    if not user_id or not ride_id:
        logger.warning("Missing user_id or ride_id in request.")
        return jsonify({"error": "user_id and ride_id are required."}), 400

    message = f"Your ride with ID {ride_id} has been confirmed."
    send_push_notification(user_id, message)
    return jsonify({"message": "Notification sent."}), 200

@notifications_bp.route('/notify/ride_cancellation', methods=['POST'])
def notify_ride_cancellation():
    """Notify user of ride cancellation."""
    data = request.json
    user_id = data.get('user_id')
    ride_id = data.get('ride_id')

    if not user_id or not ride_id:
        logger.warning("Missing user_id or ride_id in request.")
        return jsonify({"error": "user_id and ride_id are required."}), 400

    message = f"Your ride with ID {ride_id} has been cancelled."
    send_push_notification(user_id, message)
    return jsonify({"message": "Notification sent."}), 200

@notifications_bp.route('/notify/ride_reminder', methods=['POST'])
def notify_ride_reminder():
    """Notify user of upcoming ride."""
    data = request.json
    user_id = data.get('user_id')
    ride_id = data.get('ride_id')
    reminder_time = data.get('reminder_time')

    if not user_id or not ride_id or not reminder_time:
        logger.warning("Missing user_id, ride_id, or reminder_time in request.")
        return jsonify({"error": "user_id, ride_id, and reminder_time are required."}), 400

    reminder_datetime = datetime.fromisoformat(reminder_time)
    if reminder_datetime < datetime.now():
        logger.warning("Reminder time must be in the future.")
        return jsonify({"error": "reminder_time must be in the future."}), 400

    message = f"Reminder: Your ride with ID {ride_id} is coming up soon."
    delay = (reminder_datetime - datetime.now()).total_seconds()
    
    # Schedule the notification
    logger.info(f"Scheduling reminder for user {user_id} for ride {ride_id} in {delay} seconds.")
    # Here you would implement the scheduling logic, e.g., using a task queue
    # For simplicity, we will just send it immediately
    send_push_notification(user_id, message)
    
    return jsonify({"message": "Reminder notification sent."}), 200

@notifications_bp.route('/preferences', methods=['GET', 'POST'])
def user_preferences():
    """Get or set user notification preferences."""
    user_id = request.args.get('user_id')

    if request.method == 'POST':
        preferences = request.json
        save_user_preferences(user_id, preferences)
        return jsonify({"message": "Preferences updated."}), 200

    preferences = load_user_preferences(user_id)
    return jsonify(preferences), 200