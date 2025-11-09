from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional
import os
import json

class UserRegistrationForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    vehicle_type = SelectField('Vehicle Type', choices=[('car', 'Car'), ('van', 'Van'), ('bike', 'Bike')], validators=[DataRequired()])
    submit = SubmitField('Register')

class RideRequestForm(FlaskForm):
    start_location = StringField('Start Location', validators=[DataRequired()])
    destination = StringField('Destination', validators=[DataRequired()])
    ride_time = StringField('Preferred Ride Time', validators=[DataRequired()])
    submit = SubmitField('Request Ride')

class FeedbackForm(FlaskForm):
    ride_id = StringField('Ride ID', validators=[DataRequired()])
    feedback = TextAreaField('Feedback', validators=[DataRequired(), Length(max=500)])
    submit = SubmitField('Submit Feedback')

def save_form_data(form_data, filename='form_data.json'):
    directory = 'data'
    if not os.path.exists(directory):
        os.makedirs(directory)
    
    file_path = os.path.join(directory, filename)
    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            data = json.load(file)
    else:
        data = {}

    data.update(form_data)

    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

def load_form_data(filename='form_data.json'):
    file_path = os.path.join('data', filename)
    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            return json.load(file)
    return {}

def validate_form(form):
    if form.validate_on_submit():
        form_data = {
            'email': form.email.data,
            'password': form.password.data,
            'vehicle_type': form.vehicle_type.data
        }
        save_form_data(form_data)
        return True
    return False