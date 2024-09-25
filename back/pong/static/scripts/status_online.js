// This function sets up a WebSocket connection to get real-time updates on user status (online, offline, or playing)

function runsocketStatus() {

    // Creating and opening the WebSocket connection using URL for status updates
    let url = `wss://${window.location.host}/ws/status/`
    const statusSock = new WebSocket(url);

    // When the WebSocket connection is open
    statusSock.onopen = function (event) {
        console.log('Status_indicator socket is open.');
    };

    // When a message is received from the server
    statusSock.onmessage = function(event) {

        // Parse the incoming message (which is in JSON format)
        let data = JSON.parse(event.data)
        // console.log('Data received in front is : ', data);
        // If the message contains a 'status_update' type
        if (data.type == 'status_update') {
            // Find the status indicator element for the user using their user_id
            var statusIndicator = document.getElementById('status-indicator-' + data.user_id);
            if (statusIndicator) {
                // If the user is online, show a blue border
                if (data.status === 'is_online') {
                    statusIndicator.classList.remove('border', 'border-2', 'border-danger'); 
                    statusIndicator.classList.add('border', 'border-2', 'border-primary'); // bordure verte
                }
                // If the user is playing, show a red border
                else if (data.status === 'is_playing') {
                    statusIndicator.classList.remove('border', 'border-2', 'border-primary'); 
                    statusIndicator.classList.add('border', 'border-2', 'border-danger'); // bordure bleue
                }
                // If the user is offline, remove all borders
                else if (data.status === 'is_offline') {
                    statusIndicator.classList.remove('border', 'border-2', 'border-primary', 'border-danger'); // sans bordure
                }

            }
            // If the status indicator element for the user is not found
            else {
                console.log('Status Indicator Element not found for user', data.user_id);
            }
        }
    };
    // When the WebSocket connection is closed
    statusSock.onclose = function(event) {
        console.log('Status_indicator socket is closed');
    };
}
// Run the WebSocket function when the page is fully loaded
document.addEventListener('DOMContentLoaded', (event) => {
    runsocketStatus();
});