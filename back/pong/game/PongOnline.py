# Import necessary modules and classes
from ..consumers import BasePongConsumer, games_online, Game

# Define a new class PongOnline that inherits from BasePongConsumer
class PongOnline(BasePongConsumer):

    # Asynchronous method to set up an online game
    async def setup_game(self):
        # Get the current user from the WebSocket connection scope
        user = self.scope['user']  # The username of the user initiating the connection

        # Loop through all the games currently available in the 'games_online' list
        for game in games_online:
            # Check if the user is already part of an unfinished game (either as player1 or player2)
            if not game.has_finished and (game.player1 == user.username or game.player2 == user.username):
                # If found, assign this game to the current instance
                self.game = game
                break

            # If the current game is not yet assigned, check if there is an unfinished game with an empty player slot
            if not self.game and not game.has_finished and (not game.player1 or not game.player2):
                self.game = game  # Assign this available game to the user

                # If player1 is not assigned and the user is not already player2, assign the current user as player1
                if not self.game.player1 and game.player2 != user.username:
                    self.game.player1 = user.username
                # Otherwise, if player2 is not assigned and the user is not already player1, assign the user as player2
                elif not self.game.player2 and game.player1 != user.username:
                    self.game.player2 = user.username
                break  # Exit the loop once a game is found or assigned

        # If no suitable game was found, create a new one
        if not self.game:
            # Create a new Game instance with an initial score of 5 and type 'online'
            self.game = Game(5, "online")
            # Assign the current user as player1 in the newly created game
            self.game.player1 = user.username
            # Add this new game to the list of online games
            games_online.append(self.game)

