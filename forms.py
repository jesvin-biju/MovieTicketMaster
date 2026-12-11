from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, IntegerField, DateField, DecimalField, SelectField, DateTimeField, HiddenField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange
from models import User
from datetime import date

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=25)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class MovieForm(FlaskForm):
    title = StringField('Movie Title', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description', validators=[DataRequired()])
    duration = IntegerField('Duration (minutes)', validators=[DataRequired(), NumberRange(min=1)])
    release_date = DateField('Release Date', validators=[DataRequired()])
    genre = StringField('Genre', validators=[DataRequired(), Length(max=50)])
    poster_url = StringField('Poster URL', validators=[DataRequired(), Length(max=255)])
    submit = SubmitField('Save Movie')
    
    def validate_release_date(self, release_date):
        if release_date.data > date.today():
            raise ValidationError('Release date cannot be in the future.')

class TheaterForm(FlaskForm):
    name = StringField('Theater Name', validators=[DataRequired(), Length(max=100)])
    rows = IntegerField('Number of Rows', validators=[DataRequired(), NumberRange(min=1)])
    seats_per_row = IntegerField('Seats per Row', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Save Theater')

class ScreeningForm(FlaskForm):
    movie_id = SelectField('Movie', coerce=int, validators=[DataRequired()])
    theater_id = SelectField('Theater', coerce=int, validators=[DataRequired()])
    screening_time = DateTimeField('Screening Time', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    price = DecimalField('Ticket Price', validators=[DataRequired(), NumberRange(min=0.01)])
    submit = SubmitField('Save Screening')

class BookingForm(FlaskForm):
    screening_id = HiddenField('Screening ID', validators=[DataRequired()])
    selected_seats = HiddenField('Selected Seats', validators=[DataRequired()])
    submit = SubmitField('Confirm Booking')
