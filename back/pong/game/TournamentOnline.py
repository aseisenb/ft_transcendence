from ..consumers import BasePongConsumer, games_tournament_online, Game, Player
from ..models import UserProfile
import json
import time
import threading

class PongOnlineTournament(BasePongConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tournament = None # Holds the current tournament instance

    # Setup the game by assigning the user to a tournament
    async def setup_game(self):
        user = self.scope['user'].username
        found_tournament = False
        # Check if the user is already part of an ongoing tournament
        for tournament in games_tournament_online:
            if not tournament.is_finished and await tournament.has_player(user):
                self.tournament = tournament
                await self.tournament.add_player(user) # Add the player to the tournament
                found_tournament = True
                break
        # If no tournament is found, add the user to a waiting tournament
        if not found_tournament:
            for tournament in games_tournament_online:
                if not tournament.is_finished and tournament.status == "Waiting" and len(tournament.players) < 8:
                    self.tournament = tournament
                    await self.tournament.add_player(user)
                    found_tournament = True
                    break
        # If no tournament is available, create a new tournament
        if not found_tournament:
            self.tournament = TournamentOnline()
            games_tournament_online.append(self.tournament)
            await self.tournament.add_player(user)
            await self.tournament.start()

        print(f"User {user} joined tournament {self.tournament.id}")
        print(f"Current players: {[player.name for player in self.tournament.players]}")

    # Handle player disconnection
    async def disconnect(self, code):
        self.tournament = None

    # Handle incoming WebSocket messages
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        username = self.scope['user'].username
        game_data:Game = self.tournament.getupdate(username)
        if (game_data is not None):
            self.game = game_data
        if message == 'update':
            if (game_data is not None):
                game_data = await game_data.to_dict()
            player:Player = await self.tournament.get_player(username)
            if (player != None):
                player = player.player_status
            tournament_data = {
                'tournament': await self.tournament.to_dict(),
                'game_data': game_data,
                'player_status':player
            }
            # Send the update back to the client
            await self.send(text_data=json.dumps({
                'type': 'update received',
                'data': tournament_data
            }))
        elif 'pressed' in message or 'released' in message:
            await self.tournament.handle_key_event(message, username)


class TournamentOnline():
    def __init__(self):
        self.games = []  # Holds all the games in the tournament
        self.players = []  # Holds all the players in the tournament
        self.is_started = False  # Indicates whether the tournament has started
        self.status = "Waiting"  # Initial tournament status
        self.is_finished = False  # Indicates whether the tournament is finished
        self.is_running = True  # Determines if the tournament is active
        self.timer = 10  # Countdown timer for the game
        self.winner = None  # Stores the winner of the tournament
        self.qualif = None  # Determines the number of players that qualify to the next round
        self.id = len(games_tournament_online)  # Tournament ID, based on the length of the current tournaments

    # Convert the tournament state to a dictionary for serialization
    async def to_dict(self):
        return {
        'games': [await game.to_dict() for game in self.games] if self.games else [],
        'players': [await player.to_dict() for player in self.players],
        'status': self.status,
        'is_finished': self.is_finished,
        'is_running': self.is_running,
        'timer': self.timer,
        'winner': self.winner,
        'qualif': self.qualif
    }

    # Adds a player to a game within the tournament
    def add_player_to_game(self, player):
        game:Game
        for game in self.games:
            if (game.player1 == "" or game.player2 == ""):
                player.game = game
                if (player.game.player1 == ""):
                    player.game.player1 = player.name
                elif (player.game.player2 == ""):
                    player.game.player2 = player.name
                break
        # If no game is available, create a new game
        if player.game == None:
            player.game = Game(5, "online")
            player.game.player1 = player.name
            self.games.append(player.game)

    # Waits for players to join before starting the tournament
    def wait(self):
        if self.timer >= 0 and len(self.players) > 1:
            time.sleep(1)
            self.timer -= 1
        elif self.timer < 0:
            self.status = "Starting"
            # Determine the number of players that will qualify based on the number of participants
            if (len(self.players) > 4):
                self.qualif = 3
            elif len(self.players) > 2:
                self.qualif = 2
            else:
                self.qualif = 1

    # Starts the tournament, pairing players for matches
    def starting(self):
        for player in self.players:
            if player.player_status == "Waiting":
                self.add_player_to_game(player)
        for player in self.players:
            if player.game and not player.game.is_running and player.game.player1 and player.game.player2:
                player.game.start()
                player.player_status = "Playing"
                print(f"Game started for {player.name} with players {player.game.player1} and {player.game.player2}")
            if player.game and player.game.is_running:
                player.player_status = "Playing"
        self.status = "Started"

    # Handles the game logic once the tournament has started
    def started(self):
        for player in self.players:
            if player.player_status in ["Disqualified", "Qualified"]:       #parcoure les joueurs, ignore si qualifie/discalifie
                continue
            if player.player_status == "Waiting" and player.game and (player.game.player1 == "" or player.game.player2 == ""): # qualifie le joueur s'il est seul
                player.player_status = "Qualified"
            if player.game and player.game.has_finished and player.game.player1 == player.name:     # Si la partie est finie, regarde le score et determine un gagnant
                if player.game.p1_score <= player.game.p2_score:
                    player.player_status = "Disqualified"
                else:
                    player.player_status = "Qualified"
            elif player.game and player.game.has_finished and player.game.player2 == player.name:   # pareil pour player 2
                if player.game.p2_score <= player.game.p1_score:
                    player.player_status = "Disqualified"
                    player.game = None
                else:
                    player.player_status = "Qualified"
                    player.game = None
        # Check if all players are either qualified or disqualified
        if all(player.player_status in ["Qualified", "Disqualified"] for player in self.players):    #parcours les joueurs, s'ils sont tous qualif/disqualif, rentre dans les conditions
            if (self.qualif == 1):     # If it's the final round, declare a winner  
                self.status = "Ending"
                for player in self.players:
                    player.game = None
                    if (player.player_status == "Qualified"):
                        self.winner = player.name
                         # Save winner stats in the database
                        from django.db import transaction
                        with transaction.atomic():
                            winnerProfiles = UserProfile.objects.select_for_update().filter(username=self.winner)
                            if winnerProfiles.exists():
                                winnerProfile = winnerProfiles.first()
                                winnerProfile.tourn_won += 1
                                winnerProfile.update_from = "tourn update"
                                winnerProfile.save()
                                print("stats saved")
            else:   # Start the next round with qualified players
                self.games = []
                for player in self.players:
                    player.game = None
                    if (player.player_status == "Qualified"):
                        player.player_status = "Waiting"
                self.status = "Starting"
                self.qualif -= 1
                self.timer = 10
                while (self.timer >= 0):
                    time.sleep(1)
                    self.timer -= 1

    # The main tournament loop that runs in a separate thread
    def run(self):
        while self.is_running:
            if self.status == "Waiting":
                self.wait()
            if self.status == "Starting":
                self.starting()
            if self.status == "Started":
                self.started()
            if self.status == "Ending":
                self.is_finished = True
                self.is_running = False
                self.status == "Finished"
            time.sleep(0.005)

    # Add a player to the tournament     
    async def add_player(self, username):
        if self.status == "Waiting":
            for player in self.players:
                if player.name == username:
                    print(f"Player {username} is already in the tournament.")
                    return
            new_player = Player(username)
            self.players.append(new_player)
            print(f"Added player {username} to the tournament.")

    # Start the tournament in a new thread
    async def start(self):
        if (self.is_started is not True):
            self.is_started = True
            thread = threading.Thread(target=self.run)
            thread.start()

    # Check if a player is in the tournament
    async def has_player(self, username):
        for player in self.players:
            if player.name == username:
                return True
        return False
    
    # Get a player by username
    async def get_player(self, username):
        for player in self.players:
            if player.name == username:
                return player
        return None

    def getupdate(self, username):
        player: Player  # Specify that 'player' will be a Player object
        
        # Loop through all the players in the tournament
        for player in self.players:
            # If the player's name matches the provided username
            if player.name == username:
                # Return the game associated with the player
                return player.game
        # If no player with the username is found, it returns None implicitly

    async def handle_key_event(self, message, username):
        player: Player  # Specify that 'player' will be a Player object

        # Loop through all the players in the tournament
        for player in self.players:
            # If the player's name matches the provided username, break the loop
            if player.name == username:
                break

        # If no player was found or the player is not associated with a game, return early
        if player is None or player.game is None:
            return
        
        # Handle the different key event types by calling the appropriate game methods
        if message == 'key_up_pressed':
            await player.game.key_up_pressed(username)  # Player pressed the up key
        elif message == 'key_up_released':
            await player.game.key_up_released(username)  # Player released the up key
        elif message == 'key_down_pressed':
            await player.game.key_down_pressed(username)  # Player pressed the down key
        elif message == 'key_down_released':
            await player.game.key_down_released(username)  # Player released the down key

        # Handle player 2's key events if the game type is "local"
        elif message == 'p2key_up_pressed' and player.game.game_type == "local":
            player.game.p2_up = True  # Player 2 pressed the up key in a local game
        elif message == 'p2key_up_released' and player.game.game_type == "local":
            player.game.p2_up = False  # Player 2 released the up key in a local game
        elif message == 'p2key_down_pressed' and player.game.game_type == "local":
            player.game.p2_down = True  # Player 2 pressed the down key in a local game
        elif message == 'p2key_down_released' and player.game.game_type == "local":
            player.game.p2_down = False  # Player 2 released the down key in a local game

            