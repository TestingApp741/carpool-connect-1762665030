import os
import json
import logging
from flask import Flask, render_template, request, redirect, url_for, flash
from models import User, Ride, Report
from utils import Utility

app = Flask(__name__)
app.secret_key = 'your_secret_key'
logger = logging.getLogger(__name__)

class AdminDashboard:
    """Admin Dashboard for managing users, rides, and application health."""

    def __init__(self):
        self.data_directory = 'data/admin_dashboard'
        self.ensure_data_directory()

    def ensure_data_directory(self):
        """Ensure the data directory exists."""
        if not os.path.exists(self.data_directory):
            os.makedirs(self.data_directory)

    def load_user_data(self):
        """Load user data from JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'users.json'), 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            logger.warning("User data file not found. Returning empty list.")
            return []
        except json.JSONDecodeError:
            logger.error("Error decoding JSON from user data file.")
            return []

    def save_user_data(self, data):
        """Save user data to JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'users.json'), 'w') as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Failed to save user data: {e}")

    def load_ride_data(self):
        """Load ride data from JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'rides.json'), 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            logger.warning("Ride data file not found. Returning empty list.")
            return []
        except json.JSONDecodeError:
            logger.error("Error decoding JSON from ride data file.")
            return []

    def save_ride_data(self, data):
        """Save ride data to JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'rides.json'), 'w') as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Failed to save ride data: {e}")

    def load_reports(self):
        """Load reports from JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'reports.json'), 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            logger.warning("Reports file not found. Returning empty list.")
            return []
        except json.JSONDecodeError:
            logger.error("Error decoding JSON from reports file.")
            return []

    def save_reports(self, data):
        """Save reports to JSON file."""
        try:
            with open(os.path.join(self.data_directory, 'reports.json'), 'w') as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Failed to save reports: {e}")

    def get_user_activity(self):
        """Retrieve user activity for monitoring."""
        users = self.load_user_data()
        return [{"email": user['email'], "rides": user.get('rides', [])} for user in users]

    def get_ride_reports(self):
        """Retrieve ride reports for monitoring."""
        return self.load_reports()

admin_dashboard = AdminDashboard()

@app.route('/admin')
def admin_dashboard_view():
    """Render the admin dashboard."""
    user_activity = admin_dashboard.get_user_activity()
    ride_reports = admin_dashboard.get_ride_reports()
    return render_template('admin_dashboard.html', user_activity=user_activity, ride_reports=ride_reports)

@app.route('/admin/manage_users', methods=['POST'])
def manage_users():
    """Manage user data."""
    email = request.form.get('email')
    action = request.form.get('action')
    users = admin_dashboard.load_user_data()

    if action == 'add':
        if email not in [user['email'] for user in users]:
            users.append({"email": email, "rides": []})
            admin_dashboard.save_user_data(users)
            flash('User added successfully!', 'success')
        else:
            flash('User already exists!', 'warning')
    elif action == 'remove':
        users = [user for user in users if user['email'] != email]
        admin_dashboard.save_user_data(users)
        flash('User removed successfully!', 'success')

    return redirect(url_for('admin_dashboard_view'))

@app.route('/admin/manage_reports', methods=['POST'])
def manage_reports():
    """Manage ride reports."""
    report_data = request.form.get('report_data')
    reports = admin_dashboard.load_reports()
    reports.append(report_data)
    admin_dashboard.save_reports(reports)
    flash('Report added successfully!', 'success')
    return redirect(url_for('admin_dashboard_view'))

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    app.run(debug=True)