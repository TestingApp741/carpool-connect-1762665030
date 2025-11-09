import os
import json
import logging
from flask import Blueprint, request, jsonify, render_template
from werkzeug.security import generate_password_hash
from models import User
from utils import Utility

logger = logging.getLogger(__name__)
user_registration_bp = Blueprint('user_registration', __name__)

class UserRegistrationHandler:
    """Handles user registration and profile creation."""

    @staticmethod
    def register_user(data):
        """Register a new user and create a profile."""
        try:
            email = data.get('email')
            password = data.get('password')
            name = data.get('name')

            if not email or not password or not name:
                logger.warning("Missing required fields for registration.")
                return {"error": "All fields are required."}, 400

            if User.query.filter_by(email=email).first():
                logger.warning(f"Duplicate registration attempt for email: {email}")
                return {"error": "Email already registered."}, 400

            hashed_password = generate_password_hash(password)
            new_user = User(email=email, password=hashed_password, name=name)
            new_user.save()

            Utility.send_notification(email, "Registration Successful", "Welcome to the Carpool App!")

            logger.info(f"User registered successfully: {email}")
            return {"message": "Registration successful."}, 201

        except Exception as e:
            logger.error(f"User registration failed: {str(e)}")
            return {"error": "Registration failed. Please try again."}, 500

@user_registration_bp.route('/register', methods=['POST'])
def register():
    """API endpoint for user registration."""
    data = request.json
    return UserRegistrationHandler.register_user(data)

@user_registration_bp.route('/register_form', methods=['GET'])
def registration_form():
    """Render the user registration form."""
    return render_template('registration_form.html')

def create_user_data_directory():
    """Create a directory for storing user data if it doesn't exist."""
    user_data_dir = 'user_data'
    if not os.path.exists(user_data_dir):
        os.makedirs(user_data_dir)

def save_user_data(user):
    """Save user data to a JSON file."""
    create_user_data_directory()
    user_data_path = os.path.join('user_data', f"{user.email}.json")
    with open(user_data_path, 'w') as f:
        json.dump(user.to_dict(), f)

class ProfileCreationService:
    """Service for creating and managing user profiles."""

    @staticmethod
    def create_profile(user):
        """Create a user profile after registration."""
        try:
            save_user_data(user)
            logger.info(f"User profile created for: {user.email}")
        except Exception as e:
            logger.error(f"Failed to save user profile: {str(e)}")