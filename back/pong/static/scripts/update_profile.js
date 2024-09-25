// Function to retrieve the value of a specified cookie by name.

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Update profile script
// This script handles the form submission for updating the user profile. 
// It prevents the default form submission, gathers the form data, and sends
// it via a POST request to the server. Upon receiving a successful response,
// it updates the displayed username and avatar in the UI, and hides the modal.
document.getElementById('updateProfileForm').addEventListener('submit', function(event) {
    event.preventDefault();

    var formData = new FormData(this);

    fetch('/update_profile', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => {
        return response.json();
    })
    .then(data => {
        try {
            $('#profileModal').modal('hide');
            if (data.status === 'success') {
                if (formData.get('username')) {
                    document.getElementById('usernameDisplay').textContent = formData.get('username') + '!';
                }
            }
            if (data.avatar_url) {
                document.getElementById('avatarDisplay').src = `${data.avatar_url}?t=${Date.now()}`;
            }
        } catch (error) {
            console.error('Error while trying to hide modal:', error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
});