from datetime import datetime
import random
import string

def format_datetime(date_time):
    """Format datetime object into a readable string."""
    if not date_time:
        return ""
    return date_time.strftime("%B %d, %Y, %I:%M %p")

def format_date(date):
    """Format date object into a readable string."""
    if not date:
        return ""
    return date.strftime("%B %d, %Y")

def format_time(time):
    """Format time object into a readable string."""
    if not time:
        return ""
    return time.strftime("%I:%M %p")

def format_currency(amount):
    """Format a number as currency (Indian Rupees)."""
    if amount is None:
        return "₹0.00"
    return f"₹{amount:.2f}"

def generate_booking_reference():
    """Generate a unique booking reference."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{timestamp}-{random_chars}"

def get_seat_label(row, seat):
    """Convert seat coordinates to a human-readable label."""
    row_letter = chr(64 + row)  # Convert row number to letter (1 -> A, 2 -> B, etc.)
    return f"{row_letter}{seat}"

def parse_seat_label(label):
    """Parse a seat label into row and seat number."""
    if not label or len(label) < 2:
        return None, None
    
    row_letter = label[0].upper()
    row = ord(row_letter) - 64  # Convert letter to row number (A -> 1, B -> 2, etc.)
    
    try:
        seat = int(label[1:])
        return row, seat
    except ValueError:
        return None, None
