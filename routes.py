from flask import Blueprint, request, jsonify
from models import User, Ride, Message, Rating
from services import UserService, RideService, MessageService
from flask_jwt_extended import jwt_required
import logging

routes = Blueprint('routes', __name__)
logger = logging.getLogger(__name__)

@routes.route('/register', methods=['POST'])
def register_user():
    data = request.get_json()
    try:
        user = UserService.create_user(data)
        return jsonify(user.to_dict()), 201
    except Exception as e:
        logger.error(f"User registration failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/login', methods=['POST'])
def login_user():
    data = request.get_json()
    try:
        access_token = UserService.authenticate_user(data)
        return jsonify(access_token=access_token), 200
    except Exception as e:
        logger.error(f"User login failed: {e}")
        return jsonify({"error": str(e)}), 401

@routes.route('/rides', methods=['POST'])
@jwt_required()
def create_ride():
    data = request.get_json()
    try:
        ride = RideService.create_ride(data)
        return jsonify(ride.to_dict()), 201
    except Exception as e:
        logger.error(f"Ride creation failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/rides/search', methods=['GET'])
@jwt_required()
def search_rides():
    params = request.args
    try:
        rides = RideService.search_rides(params)
        return jsonify([ride.to_dict() for ride in rides]), 200
    except Exception as e:
        logger.error(f"Ride search failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/messages', methods=['POST'])
@jwt_required()
def send_message():
    data = request.get_json()
    try:
        message = MessageService.send_message(data)
        return jsonify(message.to_dict()), 201
    except Exception as e:
        logger.error(f"Message sending failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/ratings', methods=['POST'])
@jwt_required()
def rate_ride():
    data = request.get_json()
    try:
        rating = RatingService.create_rating(data)
        return jsonify(rating.to_dict()), 201
    except Exception as e:
        logger.error(f"Rating submission failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    current_user = get_jwt_identity()
    try:
        user = UserService.get_user_profile(current_user)
        return jsonify(user.to_dict()), 200
    except Exception as e:
        logger.error(f"Fetching user profile failed: {e}")
        return jsonify({"error": str(e)}), 400

@routes.route('/profile', methods=['PUT'])
@jwt_required()
def update_user_profile():
    current_user = get_jwt_identity()
    data = request.get_json()
    try:
        user = UserService.update_user_profile(current_user, data)
        return jsonify(user.to_dict()), 200
    except Exception as e:
        logger.error(f"Updating user profile failed: {e}")
        return jsonify({"error": str(e)}), 400

def create_app():
    app = Flask(__name__)
    app.register_blueprint(routes)
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)