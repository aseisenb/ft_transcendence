from ..consumers import BasePongConsumer, games_local, Game
import json

# Define a new class PongLocal that inherits from BasePongConsumer
class PongLocal(BasePongConsumer):

    # Asynchronous method to set up a game
    async def setup_game(self):
        # Get the current user from the connection scope
        user = self.scope['user']
        user1 = user.username  # Set player 1's username
        user2 = user.username + "_2"  # Simulate player 2 as an automated/local player

        # Search for an ongoing game with the same player1 and player2 in the games_local list
        for game in games_local:
            if not game.has_finished and game.player1 == user1 and game.player2 == user2:
                # If a matching game is found, assign it to the current instance and break the loop
                self.game = game
                break

        # If no existing game was found, create a new game
        if not self.game:
            self.game = Game(5, "local")  # Create a new Game object with score 5 and type 'local'
            self.game.player1 = user1  # Assign player1's username
            self.game.player2 = user2  # Assign player2's simulated username
            games_local.append(self.game)  # Add the new game to the games_local list
        else:
            # If the game exists, mark it as running
            self.game.is_running = True

    # Asynchronous method to handle disconnection events
    async def disconnect(self, close_code):
        # Print a log message indicating a local disconnect
        print("local disconnect")
        # Retrieve the current user from the scope
        user = self.scope['user']
        user1 = user.username  # Get player 1's username
        user2 = user.username + "_2"  # Get player 2's simulated username

        # Send a status update indicating the user is online
        await self.send_status_update('is_online')

        # Find the corresponding game in games_local with the matching player1 and player2
        for game in games_local:
            if not game.has_finished and game.player1 == user1 and game.player2 == user2:
                # Assign the found game to the current instance
                self.game = game
                break

        # If a game was found, mark it as not running and finished
        if self.game:
            self.game.is_running = False
            self.game.has_finished = True

    # Asynchronous method to handle incoming messages (websocket messages)
    async def receive(self, text_data):
        # Parse the incoming JSON message
        text_data_json = json.loads(text_data)
        message = text_data_json['message']  # Extract the message type

        # If the message is asking for the opponent's name, update player2's name
        if message == 'opponent_name':
            self.game.player2 = text_data_json['value']  # Set player 2's name based on the provided value
        else:
            # For any other type of message, call the parent class' receive method
            await super().receive(text_data)
