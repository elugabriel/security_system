// This file is currently not used directly if the dashboard.html uses inline script.
// It would be used if you wanted to separate the JS logic for clarity or for more complex interactions.

// Example of what might go here if separated:
/*
document.addEventListener('DOMContentLoaded', function() {
    function fetchLogs() {
        fetch('/logs')
            .then(response => response.json())
            .then(logs => {
                const logBody = document.getElementById('log-body');
                logBody.innerHTML = '';
                logs.forEach(log => {
                    const row = document.createElement('tr');
                    if (log.is_alert) {
                        row.classList.add('log-entry', 'alert');
                    }
                    row.innerHTML = `
                        <td>${log.timestamp}</td>
                        <td>${log.type}</td>
                        <td>${log.event}</td>
                        <td>${log.face_name || log.plate_number || 'N/A'}</td>
                        <td>${log.national_id || 'N/A'}</td>
                        <td>${log.vehicle_make || 'N/A'}</td>
                        <td>${log.confidence}</td>
                        <td>
                            ${log.image_path ? `<img src="/${log.image_path}" class="image-thumbnail" alt="Captured Image">` : 'N/A'}
                        </td>
                        <td>${log.is_alert}</td>
                    `;
                    logBody.appendChild(row);
                });
            })
            .catch(error => console.error('Error fetching logs:', error));
    }

    // Fetch logs every 3 seconds
    setInterval(fetchLogs, 3000);
    // Initial fetch
    fetchLogs();
});
*/