from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with bookings
    bookings = db.relationship('Booking', backref='user', lazy=True)

class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    duration = db.Column(db.Integer, nullable=False)  # Duration in minutes
    release_date = db.Column(db.Date, nullable=False)
    genre = db.Column(db.String(50), nullable=False)
    poster_url = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with screenings
    screenings = db.relationship('Screening', backref='movie', lazy=True, cascade="all, delete-orphan")

class Theater(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    rows = db.Column(db.Integer, nullable=False)  # Number of seat rows
    seats_per_row = db.Column(db.Integer, nullable=False)  # Number of seats per row
    
    # Relationship with screenings
    screenings = db.relationship('Screening', backref='theater', lazy=True)

class Screening(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movie.id'), nullable=False)
    theater_id = db.Column(db.Integer, db.ForeignKey('theater.id'), nullable=False)
    screening_time = db.Column(db.DateTime, nullable=False)
    price = db.Column(db.Float, nullable=False)
    
    # Relationship with bookings
    bookings = db.relationship('Booking', backref='screening', lazy=True, cascade="all, delete-orphan")

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    screening_id = db.Column(db.Integer, db.ForeignKey('screening.id'), nullable=False)
    booking_time = db.Column(db.DateTime, default=datetime.utcnow)
    total_price = db.Column(db.Float, nullable=False)
    
    # Relationship with seats
    seats = db.relationship('BookedSeat', backref='booking', lazy=True, cascade="all, delete-orphan")

class BookedSeat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False)
    row = db.Column(db.Integer, nullable=False)
    seat_number = db.Column(db.Integer, nullable=False)
    
    # Ensure each seat is booked only once per screening
    __table_args__ = (
        db.UniqueConstraint('booking_id', 'row', 'seat_number', name='unique_seat_booking'),
    )
