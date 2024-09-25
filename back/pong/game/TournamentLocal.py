from ..consumers import Game, games_tournament_local, Player, BasePongConsumer
import time
import threading
import json

# Define a class for local tournament functionality
class TournamentLocal():
    def __init__(self, owner):
        # Initialization of the TournamentLocal object
        self.game: Game = None  # Game object to hold the current game
        self.players = []  # List of players in the tournament
        self.maxplayer = 0  # Maximum number of players allowed
        self.playername = ""  # Placeholder for player name during input
        self.status = "SelectSize"  # Tournament status (e.g., SelectSize, Playing)
        self.is_finished = False  # Indicates if the tournament has finished
        self.is_running = True  # Indicates if the tournament is still running
        self.timer = 10  # Countdown timer for the game start
        self.winner = None  # Stores the name of the winner
        self.id = len(games_tournament_local)  # Unique ID for each tournament
        self.owner = owner  # The user who owns/created the tournament
        self.is_started = False  # Status flag to indicate if the tournament has started

    # Prepares the next match between two available players
    def prepare_next_match(self):
        if self.game is None:
            self.game = Game(5, "Local")  # Create a new local game with score limit 5
        for player in self.players:
            # Check if a new match can be started between players
            if self.status == "New_match" and player.player_status == "Waiting":
                if self.game.player1 == "":
                    self.game.player1 = player.name  # Assign the player to slot 1
                    player.game = self.game
                elif self.game.player2 == "":
                    self.game.player2 = player.name  # Assign the player to slot 2
                    player.game = self.game
                    # Start countdown for the game
                    while self.timer > 0:
                        time.sleep(1)
                        self.timer -= 1
                    player.game.start()  # Start the game
                    self.status = "Playing"  # Update tournament status to playing
                    self.timer = 10  # Reset the timer
                    break
        # If the game hasn't started, update player status to "Qualified" for player1
        if self.game.is_started == False:
            for player in self.players:
                if player.name == self.game.player1:
                    player.player_status = "Qualified"
                    self.game = None
                    player.game = None
                    self.status = "End_round"

    # Handles the result of the match, updates player statuse
    def handle_match(self):
        if (not self.game.has_finished):
            return
        player:Player
        for player in self.players:
            if (player.name == self.game.player1):
                # Check if player1 won the match
                if (self.game.p1_score > self.game.p2_score):
                    player.player_status = "Qualified"
                else:
                    player.player_status = "Disqualified"
            elif (player.name == self.game.player2):
                # Check if player2 won the match
                if (self.game.p2_score > self.game.p1_score):
                    player.player_status = "Qualified"
                else:
                    player.player_status = "Disqualified"
        # After match, reset the game and prepare for the next match
        self.game = None
        if not all(player.player_status in ["Qualified", "Disqualified"] for player in self.players):
            self.status = "New_match"
            self.prepare_next_match()
        else:
            self.status = "End_round"

    # Advances to the next round if players are qualified
    def next_round(self):
        player:Player # Specify that 'player' will be a Player object
        for player in self.players:
            if (player.player_status == "Qualified"):
                player.player_status = "Waiting"
        count = 0
        for player in self.players:
            if (player.player_status == "Waiting"):
                count += 1
                if (count >= 2):
                    self.status = "New_match"
                    return
        if (count <= 1):
            # End the tournament and declare the winner
            self.status = "Ended"
            for player in self.players:
                if (player.player_status == "Waiting"):
                    break
            self.winner = player.name
            self.is_finished = True
            self.is_running = False

    # Runs the tournament logic in a loop, determining the state of the game
    def run(self):
        while self.is_running:
            if (self.status == "Adding"):
                pass
            elif (self.status == "New_match"):
                self.prepare_next_match()
            elif (self.status == "Playing"):
                self.handle_match()
            elif (self.status == "End_round"):
                self.next_round()
            time.sleep(0.001)

    # Adds a new player to the tournament asynchronously
    async def addPlayers(self, playername):
        player:Player = Player(playername)
        self.players.append(player)

    # Starts the tournament in a separate thread
    async def start(self):
        if (self.is_started is not True):
            self.is_started = True
            thread = threading.Thread(target=self.run)
            thread.start()

    # Checks if the user is the owner of the tournament
    async def is_owner(self, user):
        if (user == self.owner):
            return (True)
        else:
            return (False)

    # Converts the tournament state to a dictionary for serialization
    async def to_dict(self):
        return {
        'games': [await self.game.to_dict() if self.game else None],
        'players': [await player.to_dict() for player in self.players],
        'status': self.status,
        'is_finished': self.is_finished,
        'is_running': self.is_running,
        'timer': self.timer,
        'winner': self.winner,
        'maxplayer': self.maxplayer,
        'playername': self.playername
    }

    # Handles key events related to player input during the game
    async def handle_key_event(self, message, username):
        if message == 'key_right_pressed' and self.status == 'SelectSize':
            if (self.maxplayer < 8):
                self.maxplayer += 1
        elif message == 'key_left_pressed' and self.status == 'SelectSize':
            if (self.maxplayer > 0):
                self.maxplayer -= 1
        elif message == 'key_enter_pressed':
            if (self.status == "SelectSize"):
                self.status = "SelectPlayerNames"
        if (self.game == None):
            return
        # Handle various key press and release events
        if message == 'key_up_pressed':
            await self.game.key_up_pressed(self.game.player1)
        elif message == 'key_up_released':
            await self.game.key_up_released(self.game.player1)
        elif message == 'key_down_pressed':
            await self.game.key_down_pressed(self.game.player1)
        elif message == 'key_down_released':
            await self.game.key_down_released(self.game.player1)
        elif message == 'p2key_up_pressed' and self.game.game_type == "Local":
            self.game.p2_up = True
        elif message == 'p2key_up_released' and self.game.game_type == "Local":
            self.game.p2_up = False
        elif message == 'p2key_down_pressed' and self.game.game_type == "Local":
            self.game.p2_down = True
        elif message == 'p2key_down_released' and self.game.game_type == "Local":
            self.game.p2_down = False


# ********************** Class overload for the local tournament *************************

# Class for managing a Pong Local Tournament, inherits from BasePongConsumer
class PongLocalTournament(BasePongConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tournament = None # Tournament object

    # Sets up the game, checking if a tournament exists or creating a new one
    async def setup_game(self):
        user = self.scope['user'].username
        found_tournament = False
        for tournament in games_tournament_local:
            if not tournament.is_finished and await tournament.is_owner(user):
                self.tournament = tournament
                found_tournament = True
                break
        if not found_tournament:
            self.tournament = TournamentLocal(user)
            games_tournament_local.append(self.tournament)
            await self.tournament.start()

     # Handles player input for entering names and navigating through the game
    async def handle_key_pressed(self, key):
        if(self.tournament.status == "SelectPlayerNames"):
            if (len(key) == 1 and key[0].isascii() and len(self.tournament.playername) < 15):
                self.tournament.playername += key
            elif (key == "Backspace"):
                self.tournament.playername = self.tournament.playername[:-1]
            elif (key == "Enter"):
                if (self.tournament.playername != ""):
                    # Check if the player name already exists in the tournament
                    player:Player
                    for player in self.tournament.players:
                        if (player.name == self.tournament.playername):
                            return
                    new_player = Player(self.tournament.playername)
                    self.tournament.players.append(new_player)
                    if (len(self.tournament.players) == self.tournament.maxplayer):
                        self.tournament.status = "New_match"
                    self.tournament.playername = ""

    # Handles the disconnection of a player, resetting the tournament
    async def disconnect(self, close_code):
        self.tournament = None

    # Processes received messages for updating the tournament state
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        username = self.scope['user'].username
        game_data:Game = self.tournament.game
        if (game_data is not None):
            self.game = game_data
        if message == 'start':
            self.tournament.status = "New_match"
        if message == 'addPlayer':
            if message.startswith('addPlayer'):
                await self.tournament.addPlayers(text_data_json['playername'])
        if message == 'update':
            if (game_data is not None):
                game_data = await game_data.to_dict()
            tournament_data = {
                'tournament': await self.tournament.to_dict(),
                'game_data': game_data
            }
            await self.send(text_data=json.dumps({
                'type': 'update received',
                'data': tournament_data
            }))
        elif message == 'key_pressed' or message == 'key_released':
            await self.handle_key_pressed(text_data_json['key'])
        elif 'pressed' in message or 'released' in message:
            await self.tournament.handle_key_event(message, username)