# MovieTicketMaster

MovieTicketMaster is a Flask-based movie ticket booking application for browsing movies, choosing screening seats, creating bookings, and managing movie theater data.

## Features

- User registration, login, logout, and booking history
- Movie, theater, and screening browsing
- Interactive seat selection with booked-seat availability
- Booking confirmation and seat management
- Admin dashboard with bookings, movies, users, and revenue statistics
- Admin tools for managing movies, theaters, screenings, and reports
- PostgreSQL database support through SQLAlchemy

## Technology Stack

- Python 3.11+
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- PostgreSQL
- HTML, CSS, and JavaScript
- Gunicorn

## Project Structure

```text
MovieTicketMaster/
├── app.py              # Flask application and database configuration
├── auth.py             # Authentication routes
├── routes.py           # User and admin routes
├── models.py           # SQLAlchemy database models
├── forms.py            # WTForms definitions
├── main.py             # Development server entry point
├── templates/          # Jinja HTML templates
├── static/             # CSS, JavaScript, and SVG assets
├── pyproject.toml      # Project dependencies
└── uv.lock             # Locked uv dependencies
```

## Prerequisites

- Python 3.11 or newer
- PostgreSQL
- `pip` or [`uv`](https://docs.astral.sh/uv/)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

### 2. Create and activate a virtual environment

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

Using `pip`:

```bash
pip install -e .
```

Or using `uv`:

```bash
uv sync
```

### 4. Create a PostgreSQL database

```sql
CREATE DATABASE movie_booking;
```

### 5. Configure environment variables

Set `DATABASE_URL` and optionally `SESSION_SECRET` in your terminal.

**Windows PowerShell:**

```powershell
$env:DATABASE_URL="postgresql://postgres:<password>@localhost:5432/movie_booking"
$env:SESSION_SECRET="<generate-a-long-random-secret>"
```

**macOS/Linux:**

```bash
export DATABASE_URL="postgresql://postgres:<password>@localhost:5432/movie_booking"
export SESSION_SECRET="<generate-a-long-random-secret>"
```

Do not commit real database credentials or secret keys to GitHub.

## Running the Application

### Development server

```bash
python main.py
```

The application will be available at:

```text
http://localhost:5000
```

### Production-style server

```bash
gunicorn main:app
```

## Default Admin Account

The application creates an admin account automatically if it does not already exist:

- Username: `admin`
- Password: `admin123`

Change this password or replace the default account before deploying the application publicly.

## Database

The application uses SQLAlchemy and automatically creates the required tables when it starts.

The models include:

- Users
- Movies
- Theaters
- Screenings
- Bookings
- Booked seats

## Security Notes

- Set a strong `SESSION_SECRET` in production.
- Store database credentials in environment variables.
- Use HTTPS for public deployments.
- Replace the default admin credentials before deployment.
- Run Flask in debug mode only during local development.

## License

Add your preferred license here, for example the MIT License.
