function runsocket(){
    // Set up the WebSocket connection URL using the current host
    let url = `wss://${window.location.host}/ws/socket-pong-local/`
    const chatSocket = new WebSocket(url);

    // Get the opponent's name from the input field
    opponent = document.getElementById('local_player2_name')
    let running = true  // Controls whether the game is still running
    let data = null
    let latestData = null;

    // Set an interval to clear the latest data every 1000 milliseconds
    let interval = setInterval(() => {
        latestData = null;
    }, 1000); 

    // Handle incoming WebSocket messages
    chatSocket.onmessage = function(e){
        data = JSON.parse(e.data)   // Parse incoming message as JSON
        if (data.type == 'connection_established')
            console.log(data);      // Log the connection established message
        else if (data.type == 'update received')
        {
            // Update the game state with data received from the server
            latestData = data.data
            paddle_speed = data.data.paddle_speed
            paddle_width = parseInt(data.data.paddle_width)
            paddle_height = parseInt(data.data.paddle_height)
            p1_x_pos = parseFloat(data.data.p1_x_pos)
            p1_y_pos = parseFloat(data.data.p1_y_pos)
            p2_x_pos = parseFloat(data.data.p2_x_pos)
            p2_y_pos = parseFloat(data.data.p2_y_pos)
            p1_score = parseInt(data.data.p1_score)
            p2_score = parseInt(data.data.p2_score)
            ball_x_pos = parseFloat(data.data.ball_x_pos)
            ball_y_pos = parseFloat(data.data.ball_y_pos)
            ball_width = parseFloat(data.data.ball_width)
            ball_x_velocity = parseFloat(data.data.ball_x_velocity)
            ball_y_velocity = parseFloat(data.data.ball_y_velocity)
            ball_x_normalspeed = parseFloat(data.data.ball_x_normalspeed)
            player1 = data.data.player1
            player2 = opponent.value
            // Check if the game has finished
            if (data.data.has_finished === true)
                running = false
        }
    }

    // Set up game parameters and canvas dimensions
    WIDTH = 600
    HEIGHT = 600
    let delay = 30

    // Paddle and ball attributes
    let paddle_speed = 5
    let paddle_width = 10
    let paddle_height = 100

    // Player 1 paddle position
    let p1_x_pos = 10
    let p1_y_pos = HEIGHT / 2 - paddle_height / 2

    // Player 2 paddle position
    let p2_x_pos = WIDTH - paddle_width - 10
    let p2_y_pos = HEIGHT / 2 - paddle_height / 2

    // Player scores
    let p1_score = 0
    let p2_score = 0

    // Paddle movement flags for both players
    let p1_up = false
    let p1_down = false
    let p2_up = false
    let p2_down = false

    // Ball attributes and initial position
    let ball_x_pos = WIDTH / 2
    let ball_y_pos = HEIGHT / 2
    let ball_width = 8
    let ball_x_velocity = -1
    let ball_y_velocity = 0
    let ball_x_normalspeed = 1

    // Player names
    let player1 = ""
    let player2 = ""

    // Get the canvas element and its 2D context for drawing
    const canvas = document.getElementById('CanvasLocal');

    // Modal handling: when the modal closes, clean up the game
    var canvasModal = document.getElementById('localMatchModal');
    let update = null
    canvasModal.addEventListener('hidden.bs.modal', function () {
        console.log("Goodbye!")
        chatSocket.close();  // Close WebSocket connection
        clearInterval(interval);  // Stop the interval
        clearInterval(update);  // Stop the update loop
        running = null;  // Mark the game as not running
    });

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
    const csrf_token = getCookie('csrftoken');

    const ctx = canvas.getContext('2d');

    async function api() {
        const response = await fetch(`/api/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrf_token,
                'Content-Type': 'application/json'
            },
            body:JSON.stringify({'test':'test'})
        });
        const data = await response.json();
        console.log('Game state:', data);
        return data;
    }



    document.addEventListener('keydown', async function(event) {
        const key = event.key;

        switch(key) {
            case 'z':
                const response = await fetch(`/api/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                break;
            case 'w':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'key_up_pressed'}));
                break;
            case 's':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'key_down_pressed'}));
                break;
            case 'ArrowUp':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'p2key_up_pressed'}));
                break;
            case 'ArrowDown':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'p2key_down_pressed'}));
                break;
            case 'p':
                await api()
        }
    });

    document.addEventListener('keyup', function(event) {
        const key = event.key;

        switch(key) {
            case 'z':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'key_up_released'}));
                break;
            case 'w':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'key_up_released'}));
                break;
            case 's':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'key_down_released'}));
                break;
            case 'ArrowUp':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'p2key_up_released'}));
                break;
            case 'ArrowDown':
                if (chatSocket.readyState === WebSocket.OPEN)
                    chatSocket.send(JSON.stringify({'message': 'p2key_down_released'}));
                break;
        }
    });

    function draw_objects(){
        ctx.fillStyle = '#5856d6';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = '#dadaf5';
        ctx.fillRect(p1_x_pos,  p1_y_pos, paddle_width, paddle_height);
        ctx.fillRect(p2_x_pos,  p2_y_pos, paddle_width, paddle_height);
        ctx.beginPath();
        ctx.arc(ball_x_pos, ball_y_pos, ball_width, 0, Math.PI * 2);
        ctx.fill();
        ctx.closePath();
        ctx.font = "25px Handjet"
        ctx.textAlign = 'center'
        ctx.fillText(p1_score, WIDTH / 4, HEIGHT / 6, 45)
        ctx.fillText(p2_score, WIDTH * 3 / 4, HEIGHT / 6, 45)
        ctx.fillText(player2, WIDTH * 3 / 4, HEIGHT / 10)
        ctx.fillText(player1, WIDTH / 4, HEIGHT / 10)
    
    }

    function get_update(){
        if (chatSocket.readyState === WebSocket.OPEN)
            chatSocket.send(JSON.stringify({'message': 'update'}));
    }

    function set_opponent(){
        if (chatSocket.readyState === WebSocket.OPEN) {
            chatSocket.send(JSON.stringify({
                'message': 'opponent_name',
                'value': opponent.value
            }));
        }
    }

    function draw(){
        if (running){
            draw_objects()
            set_opponent()
            get_update()
            requestAnimationFrame(draw);
        }
        else
        {
           ctx.fillStyle = '#5856d6'
           ctx.fillRect(0, 0, canvas.width, canvas.height);
           ctx.fillStyle = 'red';
           ctx.textAlign = 'center'
           ctx.textBaseline = "middle"
           ctx.font = "40px Handjet"
           ctx.fillText("Game Over", WIDTH/2, HEIGHT/2 - 20)
           let win_message
           if (p1_score > p2_score){
               win_message = player1 + " won the match"
           }
           else
               win_message = player2 + " won the match"
           ctx.fillStyle = '#dadaf5'
           ctx.textBaseline = 'center'
           ctx.fillText(win_message, WIDTH/2, HEIGHT/2 + 20)
           clearInterval(interval)
           chatSocket.close()
        }
    }

    draw();
    }
    runsocket()


