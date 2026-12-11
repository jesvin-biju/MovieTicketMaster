document.addEventListener('DOMContentLoaded', function() {
    // Date and time formatting for the screening form
    const screeningTimeInput = document.getElementById('screening_time');
    if (screeningTimeInput) {
        // Use flatpickr or a similar library if available, otherwise rely on browser's datetime-local input
        if (typeof flatpickr !== 'undefined') {
            flatpickr(screeningTimeInput, {
                enableTime: true,
                dateFormat: 'Y-m-d H:i',
                minDate: 'today'
            });
        }
    }
    
    // Delete confirmation
    const deleteButtons = document.querySelectorAll('.delete-btn');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item? This action cannot be undone!')) {
                e.preventDefault();
            }
        });
    });
    
    // Poster URL preview for movie form
    const posterUrlInput = document.getElementById('poster_url');
    const posterPreview = document.getElementById('poster-preview');
    
    if (posterUrlInput && posterPreview) {
        // Update preview when URL changes
        posterUrlInput.addEventListener('input', function() {
            const url = this.value.trim();
            if (url) {
                posterPreview.innerHTML = `
                    <div class="mt-3">
                        <p>Poster Preview:</p>
                        <div class="bg-dark p-2 rounded" style="max-width: 200px;">
                            <img src="${url}" class="img-fluid" alt="Poster preview">
                        </div>
                    </div>
                `;
            } else {
                posterPreview.innerHTML = '';
            }
        });
        
        // Trigger preview for existing URL
        if (posterUrlInput.value) {
            posterUrlInput.dispatchEvent(new Event('input'));
        }
    }
    
    // Initialize charts for the reports page if Chart.js is available
    if (typeof Chart !== 'undefined') {
        const revenueChartCanvas = document.getElementById('revenueChart');
        
        if (revenueChartCanvas) {
            const revenueData = JSON.parse(revenueChartCanvas.dataset.revenue || '[]');
            new Chart(revenueChartCanvas, {
                type: 'bar',
                data: {
                    labels: revenueData.map(item => item.title),
                    datasets: [{
                        label: 'Revenue (₹)',
                        data: revenueData.map(item => item.revenue),
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    }
});
