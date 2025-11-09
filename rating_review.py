import os
import json
import logging
from flask import Blueprint, request, jsonify
from models import Rating, User
from utils import Utility

logger = logging.getLogger(__name__)
rating_review_bp = Blueprint('rating_review', __name__)

DATA_DIR = 'data/rating_reviews'
RATINGS_FILE = os.path.join(DATA_DIR, 'ratings.json')

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def load_ratings():
    if os.path.exists(RATINGS_FILE):
        with open(RATINGS_FILE, 'r') as file:
            return json.load(file)
    return []

def save_ratings(ratings):
    with open(RATINGS_FILE, 'w') as file:
        json.dump(ratings, file)

@rating_review_bp.route('/submit_rating', methods=['POST'])
def submit_rating():
    data = request.get_json()
    try:
        user_id = data['user_id']
        rating_value = data['rating']
        review_text = data.get('review', '')

        if not (1 <= rating_value <= 5):
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400

        ratings = load_ratings()
        new_rating = {
            'user_id': user_id,
            'rating': rating_value,
            'review': review_text
        }
        ratings.append(new_rating)
        save_ratings(ratings)

        Utility.send_notification(user_id, "New Rating Submitted", "Thank you for your feedback!")
        logger.info(f"Rating submitted by user {user_id}: {rating_value} - {review_text}")
        return jsonify({'message': 'Rating submitted successfully'}), 201

    except KeyError as e:
        logger.error(f"Missing key in request data: {e}")
        return jsonify({'error': 'Invalid data provided'}), 400
    except Exception as e:
        logger.exception("An error occurred while submitting the rating")
        return jsonify({'error': 'Internal server error'}), 500

@rating_review_bp.route('/retrieve_reviews', methods=['GET'])
def retrieve_reviews():
    try:
        ratings = load_ratings()
        return jsonify(ratings), 200
    except Exception as e:
        logger.exception("An error occurred while retrieving reviews")
        return jsonify({'error': 'Internal server error'}), 500

@rating_review_bp.route('/rating_statistics', methods=['GET'])
def rating_statistics():
    try:
        ratings = load_ratings()
        if not ratings:
            return jsonify({'average_rating': 0, 'total_reviews': 0}), 200

        total_rating = sum(r['rating'] for r in ratings)
        total_reviews = len(ratings)
        average_rating = total_rating / total_reviews

        return jsonify({
            'average_rating': average_rating,
            'total_reviews': total_reviews
        }), 200

    except Exception as e:
        logger.exception("An error occurred while calculating rating statistics")
        return jsonify({'error': 'Internal server error'}), 500

def register_routes(app):
    app.register_blueprint(rating_review_bp)