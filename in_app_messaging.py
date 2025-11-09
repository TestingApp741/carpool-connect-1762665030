import os
import json
import logging
from flask import Blueprint, request, jsonify
from models import Message, User
from utils import send_notification

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create a blueprint for in-app messaging
messaging_bp = Blueprint('messaging', __name__)

# Ensure the messages directory exists
messages_dir = 'data/messages'
os.makedirs(messages_dir, exist_ok=True)

def load_messages() -> Dict[str, Any]:
    """Load messages from the JSON file."""
    try:
        with open(os.path.join(messages_dir, 'messages.json'), 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Error decoding JSON: {e}")
        return {}

def save_messages(messages: Dict[str, Any]) -> None:
    """Save messages to the JSON file."""
    try:
        with open(os.path.join(messages_dir, 'messages.json'), 'w') as f:
            json.dump(messages, f, indent=4)
    except IOError as e:
        logger.error(f"Error saving messages: {e}")

@messaging_bp.route('/send_message', methods=['POST'])
def send_message():
    """Send a message between users."""
    data = request.json
    sender_id = data.get('sender_id')
    recipient_id = data.get('recipient_id')
    content = data.get('content')

    if not sender_id or not recipient_id or not content:
        return jsonify({'error': 'Missing required fields'}), 400

    messages = load_messages()
    message_id = len(messages) + 1
    message = {
        'id': message_id,
        'sender_id': sender_id,
        'recipient_id': recipient_id,
        'content': content,
        'timestamp': request.json.get('timestamp', None)
    }

    messages[message_id] = message
    save_messages(messages)

    # Notify the recipient
    send_notification(recipient_id, f"You have a new message from {sender_id}: {content}")

    logger.info(f"Message sent from {sender_id} to {recipient_id}: {content}")
    return jsonify({'message': 'Message sent successfully', 'message_id': message_id}), 201

@messaging_bp.route('/retrieve_messages/<user_id>', methods=['GET'])
def retrieve_messages(user_id):
    """Retrieve messages for a specific user."""
    messages = load_messages()
    user_messages = [msg for msg in messages.values() if msg['recipient_id'] == user_id or msg['sender_id'] == user_id]

    logger.info(f"Retrieved {len(user_messages)} messages for user {user_id}")
    return jsonify(user_messages), 200

@messaging_bp.route('/message_notification/<user_id>', methods=['GET'])
def message_notification(user_id):
    """Check for new messages for a user."""
    messages = load_messages()
    user_messages = [msg for msg in messages.values() if msg['recipient_id'] == user_id]

    if user_messages:
        logger.info(f"User {user_id} has new messages.")
        return jsonify({'new_messages': True, 'count': len(user_messages)}), 200
    else:
        logger.info(f"No new messages for user {user_id}.")
        return jsonify({'new_messages': False, 'count': 0}), 200

# Register the blueprint in the main application
def register_messaging_routes(app):
    app.register_blueprint(messaging_bp, url_prefix='/api')