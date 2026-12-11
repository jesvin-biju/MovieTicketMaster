from flask import render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import current_user, login_required
from app import app, db
from models import Movie, Theater, Screening, Booking, BookedSeat
from forms import MovieForm, TheaterForm, ScreeningForm, BookingForm
from datetime import datetime
import json

# Home page - shows all movies
@app.route('/')
def index():
    movies = Movie.query.order_by(Movie.release_date.desc()).all()
    
    # Get upcoming screenings for the homepage
    upcoming_screenings = Screening.query\
        .filter(Screening.screening_time > datetime.now())\
        .order_by(Screening.screening_time)\
        .limit(6)\
        .all()
        
    return render_template('index.html', movies=movies, upcoming_screenings=upcoming_screenings)
    
# Screenings page - shows all screenings
@app.route('/screenings')
def all_screenings():
    # Get all upcoming screenings
    upcoming_screenings = Screening.query\
        .filter(Screening.screening_time > datetime.now())\
        .order_by(Screening.screening_time)\
        .all()
        
    return render_template('screenings.html', screenings=upcoming_screenings)

# Movie details page
@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    screenings = Screening.query.filter_by(movie_id=movie_id).order_by(Screening.screening_time).all()
    return render_template('movie_detail.html', movie=movie, screenings=screenings)

# Seat selection page
@app.route('/screening/<int:screening_id>/seats', methods=['GET'])
@login_required
def seat_selection(screening_id):
    screening = Screening.query.get_or_404(screening_id)
    
    # Get all booked seats for this screening
    bookings = Booking.query.filter_by(screening_id=screening_id).all()
    booked_seats = []
    for booking in bookings:
        for seat in booking.seats:
            booked_seats.append({'row': seat.row, 'seat': seat.seat_number})
    
    form = BookingForm()
    form.screening_id.data = screening_id
    
    return render_template(
        'seat_selection.html', 
        screening=screening, 
        theater=screening.theater,
        movie=screening.movie,
        booked_seats=booked_seats,
        form=form
    )

# Process booking
@app.route('/booking', methods=['POST'])
@login_required
def create_booking():
    form = BookingForm()
    if form.validate_on_submit():
        screening_id = form.screening_id.data
        screening = Screening.query.get_or_404(screening_id)
        
        # Parse selected seats from the form
        try:
            selected_seats_json = form.selected_seats.data
            selected_seats = json.loads(selected_seats_json)
        except json.JSONDecodeError:
            flash('Invalid seat selection', 'danger')
            return redirect(url_for('seat_selection', screening_id=screening_id))
        
        if not selected_seats:
            flash('Please select at least one seat', 'danger')
            return redirect(url_for('seat_selection', screening_id=screening_id))
        
        # Calculate total price
        total_price = screening.price * len(selected_seats)
        
        # Create booking
        booking = Booking(
            user_id=current_user.id,
            screening_id=screening_id,
            total_price=total_price
        )
        db.session.add(booking)
        
        # Add all selected seats
        for seat in selected_seats:
            booked_seat = BookedSeat(
                booking=booking,
                row=seat['row'],
                seat_number=seat['seat']
            )
            db.session.add(booked_seat)
        
        try:
            db.session.commit()
            flash('Booking successful!', 'success')
            return redirect(url_for('booking_confirmation', booking_id=booking.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating booking: {str(e)}', 'danger')
            return redirect(url_for('seat_selection', screening_id=screening_id))
    
    flash('Invalid form submission', 'danger')
    return redirect(url_for('index'))

# Booking confirmation page
@app.route('/booking/<int:booking_id>/confirmation')
@login_required
def booking_confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Ensure the user can only see their own bookings
    if booking.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    
    return render_template('booking_confirmation.html', booking=booking)

# User booking history
@app.route('/bookings')
@login_required
def booking_history():
    now = datetime.now()
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_time.desc()).all()
    return render_template('booking_history.html', bookings=bookings, now=now)

# API to check seat availability
@app.route('/api/screening/<int:screening_id>/seats', methods=['GET'])
def get_booked_seats(screening_id):
    screening = Screening.query.get_or_404(screening_id)
    
    # Get all booked seats for this screening
    bookings = Booking.query.filter_by(screening_id=screening_id).all()
    booked_seats = []
    for booking in bookings:
        for seat in booking.seats:
            booked_seats.append({'row': seat.row, 'seat': seat.seat_number})
    
    return jsonify({
        'theater': {
            'rows': screening.theater.rows,
            'seats_per_row': screening.theater.seats_per_row
        },
        'booked_seats': booked_seats
    })

# Admin dashboard
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        abort(403)
    
    movies = Movie.query.order_by(Movie.created_at.desc()).all()
    theaters = Theater.query.all()
    screenings = Screening.query.order_by(Screening.screening_time).all()
    
    # Simple statistics for the dashboard
    total_bookings = Booking.query.count()
    total_movies = Movie.query.count()
    total_users = len(set([booking.user_id for booking in Booking.query.all()]))
    
    # Calculate revenue
    revenue = sum([booking.total_price for booking in Booking.query.all()])
    
    return render_template(
        'admin/dashboard.html',
        movies=movies,
        theaters=theaters,
        screenings=screenings,
        total_bookings=total_bookings,
        total_movies=total_movies,
        total_users=total_users,
        revenue=revenue
    )

# Admin - Add/Edit Movie
@app.route('/admin/movie/new', methods=['GET', 'POST'])
@app.route('/admin/movie/<int:movie_id>/edit', methods=['GET', 'POST'])
@login_required
def movie_form(movie_id=None):
    if not current_user.is_admin:
        abort(403)
    
    if movie_id:
        movie = Movie.query.get_or_404(movie_id)
        form = MovieForm(obj=movie)
    else:
        movie = None
        form = MovieForm()
    
    if form.validate_on_submit():
        if movie is None:
            movie = Movie()
        
        form.populate_obj(movie)
        
        if movie_id is None:
            db.session.add(movie)
        
        try:
            db.session.commit()
            flash('Movie saved successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving movie: {str(e)}', 'danger')
    
    return render_template('admin/movie_form.html', form=form, movie=movie)

# Admin - Delete Movie
@app.route('/admin/movie/<int:movie_id>/delete', methods=['POST'])
@login_required
def delete_movie(movie_id):
    if not current_user.is_admin:
        abort(403)
    
    movie = Movie.query.get_or_404(movie_id)
    
    try:
        db.session.delete(movie)
        db.session.commit()
        flash('Movie deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting movie: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))

# Admin - Add/Edit Theater
@app.route('/admin/theater/new', methods=['GET', 'POST'])
@app.route('/admin/theater/<int:theater_id>/edit', methods=['GET', 'POST'])
@login_required
def theater_form(theater_id=None):
    if not current_user.is_admin:
        abort(403)
    
    if theater_id:
        theater = Theater.query.get_or_404(theater_id)
        form = TheaterForm(obj=theater)
    else:
        theater = None
        form = TheaterForm()
    
    if form.validate_on_submit():
        if theater is None:
            theater = Theater()
        
        form.populate_obj(theater)
        
        if theater_id is None:
            db.session.add(theater)
        
        try:
            db.session.commit()
            flash('Theater saved successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving theater: {str(e)}', 'danger')
    
    return render_template('admin/theater_form.html', form=form, theater=theater)

# Admin - Delete Theater
@app.route('/admin/theater/<int:theater_id>/delete', methods=['POST'])
@login_required
def delete_theater(theater_id):
    if not current_user.is_admin:
        abort(403)
    
    theater = Theater.query.get_or_404(theater_id)
    
    try:
        db.session.delete(theater)
        db.session.commit()
        flash('Theater deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting theater: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))

# Admin - Add/Edit Screening
@app.route('/admin/screening/new', methods=['GET', 'POST'])
@app.route('/admin/screening/<int:screening_id>/edit', methods=['GET', 'POST'])
@login_required
def screening_form(screening_id=None):
    if not current_user.is_admin:
        abort(403)
    
    form = ScreeningForm()
    
    # Populate the select fields with movies and theaters
    form.movie_id.choices = [(m.id, m.title) for m in Movie.query.order_by(Movie.title).all()]
    form.theater_id.choices = [(t.id, t.name) for t in Theater.query.order_by(Theater.name).all()]
    
    if screening_id:
        screening = Screening.query.get_or_404(screening_id)
        if request.method == 'GET':
            form = ScreeningForm(obj=screening)
            form.movie_id.choices = [(m.id, m.title) for m in Movie.query.order_by(Movie.title).all()]
            form.theater_id.choices = [(t.id, t.name) for t in Theater.query.order_by(Theater.name).all()]
    else:
        screening = None
    
    if form.validate_on_submit():
        if screening is None:
            screening = Screening()
        
        form.populate_obj(screening)
        
        if screening_id is None:
            db.session.add(screening)
        
        try:
            db.session.commit()
            flash('Screening saved successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving screening: {str(e)}', 'danger')
    
    return render_template('admin/screening_form.html', form=form, screening=screening)

# Admin - Delete Screening
@app.route('/admin/screening/<int:screening_id>/delete', methods=['POST'])
@login_required
def delete_screening(screening_id):
    if not current_user.is_admin:
        abort(403)
    
    screening = Screening.query.get_or_404(screening_id)
    
    try:
        db.session.delete(screening)
        db.session.commit()
        flash('Screening deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting screening: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))

# Admin - Reports
@app.route('/admin/reports')
@login_required
def admin_reports():
    if not current_user.is_admin:
        abort(403)
    
    try:
        # Get total revenue by movie
        movie_revenue = db.session.query(
            Movie.title,
            db.func.sum(Booking.total_price).label('revenue')
        ).join(Screening, Screening.movie_id == Movie.id) \
         .join(Booking, Booking.screening_id == Screening.id) \
         .group_by(Movie.id) \
         .order_by(db.desc('revenue')) \
         .all()
        
        # Bookings by day section removed
        
        # Get most popular movies by booking count
        popular_movies = db.session.query(
            Movie.title,
            db.func.count(Booking.id).label('booking_count')
        ).join(Screening, Screening.movie_id == Movie.id) \
         .join(Booking, Booking.screening_id == Screening.id) \
         .group_by(Movie.id) \
         .order_by(db.desc('booking_count')) \
         .limit(5) \
         .all()
        
        # Handle empty result sets
        if not movie_revenue:
            movie_revenue_list = []
        else:
            # Convert movie revenue data to serializable format
            movie_revenue_list = []
            for row in movie_revenue:
                # Ensure revenue is a float, not Decimal
                revenue = float(row.revenue) if row.revenue is not None else 0.0
                movie_revenue_list.append({
                    'title': row.title,
                    'revenue': revenue
                })
                
        # Bookings by day processing removed
        
        if not popular_movies:
            popular_movies_list = []
        else:
            # Convert popular movies data to serializable format
            popular_movies_list = []
            for row in popular_movies:
                popular_movies_list.append({
                    'title': row.title,
                    'booking_count': int(row.booking_count)
                })
        
        return render_template(
            'admin/report.html',
            movie_revenue=movie_revenue_list,
            popular_movies=popular_movies_list
        )
    except Exception as e:
        # Handle any exceptions that occur during query execution
        flash(f'Error generating reports: {str(e)}', 'danger')
        app.logger.error(f'Reports page error: {str(e)}')
        return redirect(url_for('admin_dashboard'))
