document.addEventListener('DOMContentLoaded', function() {
    // Variables
    const seatsContainer = document.getElementById('seats-container');
    const selectedSeatsCounter = document.getElementById('selected-seats-count');
    const totalPriceElement = document.getElementById('total-price');
    const selectedSeatsInput = document.getElementById('selected_seats');
    const seatSubmitBtn = document.getElementById('seat-submit-btn');
    
    // Get data from the page
    const theaterData = JSON.parse(document.getElementById('theater-data').textContent);
    const bookedSeatsData = JSON.parse(document.getElementById('booked-seats-data').textContent);
    const ticketPrice = parseFloat(document.getElementById('ticket-price').textContent);
    
    // Track selected seats
    let selectedSeats = [];
    
    // Initialize the seat layout
    function initializeSeatLayout() {
        // Clear existing content
        seatsContainer.innerHTML = '';
        
        // Create rows and seats
        for (let row = 1; row <= theaterData.rows; row++) {
            const rowDiv = document.createElement('div');
            rowDiv.className = 'seat-row';
            
            // Add row label (A, B, C, etc.)
            const rowLabel = document.createElement('div');
            rowLabel.className = 'row-label';
            rowLabel.textContent = String.fromCharCode(64 + row); // Convert 1 to A, 2 to B, etc.
            rowDiv.appendChild(rowLabel);
            
            // Create seats in this row
            for (let seat = 1; seat <= theaterData.seats_per_row; seat++) {
                const seatDiv = document.createElement('div');
                seatDiv.className = 'seat';
                seatDiv.dataset.row = row;
                seatDiv.dataset.seat = seat;
                seatDiv.textContent = seat;
                
                // Check if this seat is already booked
                const isBooked = bookedSeatsData.some(bookedSeat => 
                    bookedSeat.row === row && bookedSeat.seat === seat
                );
                
                if (isBooked) {
                    seatDiv.classList.add('booked');
                } else {
                    // Add click event only for unbooked seats
                    seatDiv.addEventListener('click', function() {
                        toggleSeatSelection(this);
                    });
                }
                
                rowDiv.appendChild(seatDiv);
            }
            
            seatsContainer.appendChild(rowDiv);
        }
    }
    
    // Toggle seat selection
    function toggleSeatSelection(seatElement) {
        const row = parseInt(seatElement.dataset.row);
        const seat = parseInt(seatElement.dataset.seat);
        
        // If already selected, deselect it
        const existingIndex = selectedSeats.findIndex(s => s.row === row && s.seat === seat);
        
        if (existingIndex !== -1) {
            // Remove from selected seats
            selectedSeats.splice(existingIndex, 1);
            seatElement.classList.remove('selected');
        } else {
            // Add to selected seats
            selectedSeats.push({ row, seat });
            seatElement.classList.add('selected');
        }
        
        // Update UI
        updateSelectedSeatsInfo();
    }
    
    // Update selected seats counter and total price
    function updateSelectedSeatsInfo() {
        // Update counter
        selectedSeatsCounter.textContent = selectedSeats.length;
        
        // Update total price
        const totalPrice = selectedSeats.length * ticketPrice;
        totalPriceElement.textContent = totalPrice.toFixed(2);
        
        // Update hidden form input
        selectedSeatsInput.value = JSON.stringify(selectedSeats);
        
        // Enable/disable submit button
        seatSubmitBtn.disabled = selectedSeats.length === 0;
    }
    
    // Initialize the seat layout
    initializeSeatLayout();
    
    // Initialize the form
    updateSelectedSeatsInfo();
});
