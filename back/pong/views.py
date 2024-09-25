from django.shortcuts import redirect, render
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from .models import UserProfile, Match, Friend
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.core.validators import FileExtensionValidator
from django.contrib import messages
from django.core.exceptions import ValidationError
import requests
import os
from .forms import RegisterForm, LoginForm
from django.core.files.base import ContentFile
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import logging

# *********************************** HOME ***********************************

# The function home is defined to handle requests to the homepage
def home(request):
	context = {} # empty dictionary with key-value pairs used to path it to page.html
	user = request.user # retrieves the currently logged-in user
	# if user is loggeg in get the data
	if (request.user.is_authenticated):
		context['id'] = user.id
		context['user'] = user
		context['username'] = user.username
		context['avatar'] = user.avatar.url
		# Get all user profiles except for the currently logged-in user
		# This helps display a list of other users to connect with
		context['users'] = UserProfile.objects.all().exclude(username=user.username)
		# Get the list of friends of the logged-in user
		context['friends'] = friends_list(user)
		# Get the match statistics for the logged-in user
		context['stats'] = match_stats(user)
	return render(request, 'page.html', context)


# *********************************** LOGIN ***********************************

def sign_in(request):
	# 1. Check if the request method is POST
	if request.method == 'POST':
		# 2. Create a LoginForm instance with the data from the submitted form
		loginform = LoginForm(request.POST)
		# 3. Check if the form data is valid
		if loginform.is_valid():
			# 4. Authenticate the user using the provided username and password
			user=authenticate(
				username=loginform.cleaned_data['username'],
				password=loginform.cleaned_data['password']
			)
			# 5. Check if the user was found
			if user is not None:
				# login(request, user)
				# 6. Store the user's ID in the session for future use
				request.session['id'] = user.id
				# 7. Redirect to the verification page
				return redirect('verify-view')
				# messages.success(request, 'You are now logged in!')
			else:
				# 8. Show an error message if the username or password is invalid
				messages.error(request, 'Invalid username or password')
	else:
		# 9. If the request is not a POST (e.g., a GET request), create an empty LoginForm
		loginform=LoginForm()
	# 10. Redirect to the home page if the request method was not POST
	return redirect('home')


def register(request):
	# 1. Check if the request method is POST (which indicates that the form has been submitted)
	if request.method == 'POST':
		# 2. Create a form instance with the submitted data
		registerform = RegisterForm(request.POST)
		# 3. Check if the form data is valid
		if registerform.is_valid():
			# 4. Extract the username from the cleaned data
			username=registerform.cleaned_data['username']
			# 5. Check if the username already exists in the database
			if UserProfile.objects.filter(username=username).exists():
				# 6. Show an error message if the username is taken
				messages.error(request, 'This username is already used!')
				# 7. Redirect to home page
				return redirect('home')
			# 8. Extract the password from the cleaned data
			mdp=registerform.cleaned_data['password']
			# 9. Extract the email from the cleaned data
			email=registerform.cleaned_data['email']
			# 10. Check if the email is already in use
			if UserProfile.objects.filter(email=email).exists():
				# 11. Show an error message if the email is taken
				messages.error(request, 'This email is already in use...')
				return redirect('home')
			
			# 12. Create a new user with the provided username, password, and email
			new_user = UserProfile.objects.create_user(username=username, password=mdp, email=email)
			# return redirect('verify-view')
			# 13. Log the new user in automatically (optional step)
			login(request, new_user)
			# 14. Show a success message after account creation
			messages.success(request, 'Account created successfully!')
			return redirect('home')
		else:
			# If the form is not valid, show an error message
			messages.error(request, 'Invalid form data')
	else:
		# If the request method is not POST, create an empty form
		registerform = RegisterForm()
	return redirect('home')


def update_profile(request):
    if request.method == 'GET':
        return JsonResponse({'status': 'error', 'message': 'GET method not allowed'}) # Block GET requests, only allow POST for updates
	# Get the current user and their existing username
    user = request.user
    old_username = user.username
    new_username = request.POST.get('username') # Get the new username and profile picture from the form
    new_profile_picture = request.FILES.get('profile_picture')
	# Check if the new username is provided and valid (not empty or whitespace)
    if new_username and not new_username.isspace():
		# Make sure the username isn't already taken by another user
        if UserProfile.objects.filter(username=new_username).exists() and new_username != old_username:
            return JsonResponse({'status': 'error', 'message': 'Username is already taken'})
        user.username = new_username # Update the username

	# If a new profile picture is provided, validate and update it
    if new_profile_picture:
        validate = FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])
        try:
            validate(new_profile_picture) # Validate that the picture has the correct file type
        except ValidationError as e:
            return JsonResponse({'status': 'error', 'message': 'Invalid file type, only jpg, jpeg and png are allowed'}) # Return an error if the file type is invalid
        if user.avatar:
            user.avatar.delete(save=False) # If the user already has a profile picture, delete it
        new_profile_picture.name = user.username # Rename the new picture to match the username
        user.avatar = new_profile_picture # Update the user's avatar with the new picture

    user.save() # Save the updated user information
	# Return a success message along with the new avatar's URL
    return JsonResponse({'status': 'success', 'message': 'Profile updated successfully', 'avatar_url': user.avatar.url})

# This is a decorator that ensures the user must be logged in to access this view
@login_required
def logout_view(request):
	logout(request) #logout from the accout
	messages.success(request, 'You are logged out!')
	return redirect('home')

# Get an image from a given URL and return the image data
# A GET request is a way of asking a server to send back information
def save_image(image_url):
    response = requests.get(image_url) # using of a requests library to send a get request to the specified image_url
    if response.status_code == 200:
        return ContentFile(response.content)
    else:
        return None

# never_cache is a Django decorator that ensures that the response of the view is never cached. 
# This is important for security, when dealing with authentication flows where sensitive data might be exposed if cached.
# The functions auth handles authentication and user profile creation using the OAuth2 protocol.
# request parameter is an HTTP request object that contains details about the incoming request.
@never_cache
def auth(request):
	# 1. Accessing query string parameters, e.g., /auth?code=12345 (an authorization code, which the server will exchange for an access token)
	code = request.GET.get('code')
	# 2. Fetches the UID from .env. This is used to authenticate the application when requesting an access token from the OAuth server
	uid = os.environ.get('UID')
	# 3. Fetches the SECRET (the application's client secret) from .env
	secret = os.environ.get('SECRET')
	# 4. This is the URL where the app will send a request to exchange the authorization code for an access token
	token_url = 'http://api.intra.42.fr/oauth/token'
	# 5. This is a data for token request that contains all the necessary info required by the OAuth provider to authenticate an app
	data = {
		'grant_type': 'authorization_code',
		'client_id': uid,
		'client_secret': secret,
		'code': code,
		'redirect_uri': 'https://localhost:8001/oauth',
	}
	# 6. This sends a POST request to the token endpoint to exchange the authorization code for an access token.
	# POST method is used in APIs to submit data to be processed
	response = requests.post(token_url, data=data)
	if (response.status_code != 200):
		return HttpResponse('<h1>Failed to get access token</h1>')
	# 7. This extracts the Access Token which is required to make authenticated requests to the OAuth provider's API
	# The method response.json() is called to convert the JSON response into a Python dictionary. 
	# The raw response is in JSON format, and it needed to be parsed.
	access_token = response.json()['access_token']
	# 8. Get user information
	# GET method, which is used for retrieving data from a server. It's asking the API to send back info about the user associated with the access token
	# Bearer token grants access to resources
	response = requests.get('https://api.intra.42.fr/v2/me', headers={'Authorization': 'Bearer ' + access_token})
	if (response.status_code != 200):
		return HttpResponse('<h1>Failed to get user info</h1>')
	# 9. Extract user info
	intra_login = response.json()['login']
	intra_email = response.json()['email']
	intra_picture = response.json()['image']['link']
	# 10. Save user profile picture
	picture = save_image(intra_picture)
	# 11. Checking if a user already exists in the database
	user = UserProfile.objects.filter(username=intra_login).first()
	# 12. If don't exist create a new user using a create_user() method which comes from user management library
	# Save user avatar
	if user is None:
		user = UserProfile.objects.create_user(username=intra_login, email=intra_email)
		if (picture is not None):
			if user.avatar.url != "/media/avatars/person-circle.png":
				user.avatar.delete()
			picture.name = user.username
			user.avatar.save('intra_img.jpg', picture, save=True)
	# 13. This logs the user into the Django session
	login(request, user)
	# 14, Display a success message to the user
	messages.success(request, 'You are now logged in!')
	# 15. This line redirects the user to a home page
	return redirect('home')

# *********************************** MATCH ***********************************

def match_history(user):
	user = user.username
	matches = Match.objects.filter(player1=user) | Match.objects.filter(player2=user)
	l = []
	for match in matches:
		time = match.timestamp.strftime('%d/%m/%Y %H:%M')
		if match.player1 == user:
			user_score = match.player1_score
			opponent_score = match.player2_score
			opponent_name = match.player2
		else:
			user_score = match.player2_score
			opponent_score = match.player1_score
			opponent_name = match.player1
		match_result = {
        "opponent_name": opponent_name,
        "opponent_score": opponent_score,
        "user_score": user_score,
        "time": time,
		}
		if (user_score > opponent_score):
			match_result["result"] = "Win"
		elif (user_score < opponent_score):
			match_result["result"] = "Loss"
		l.append(match_result)
	return l

def match_stats(user):
	profiles = UserProfile.objects.filter(username=user)
	userProfile = None
	if profiles.exists():
		userProfile = profiles.first()
	else:
		return None
	won = userProfile.matches_won
	lost = userProfile.matches_lost
	total = won + lost
	tourn = userProfile.tourn_won
	if total == 0:
		won_perc = 0
		lost_perc = 0
	else:
		won_perc = round(won / total * 100)
		lost_perc = round(lost / total * 100)
	matches_hist = match_history(user)
	stats = {
		'won': won,
		'lost': lost,
		'wp': won_perc,
		'lp': lost_perc,
		'total': lost + won,
		'tourn': tourn,
		'id': userProfile.id,
		'matches': matches_hist,
		'joined': userProfile.date_joined.strftime('%B %d, %Y'),
    }
	return stats

# *********************************** FRIENDS ***********************************

def friends_list(user):
	friends = Friend.objects.filter(sender=user, status='accepted') | Friend.objects.filter(receiver=user, status='accepted')
	profiles = []
	for friend in friends:
		if friend.sender == user:
			profiles.append(UserProfile.objects.get(username=friend.receiver))
		else:
			profiles.append(UserProfile.objects.get(username=friend.sender))
	friends_l = []
	for profile in profiles:
		friends_l.append(profile)

	invites = Friend.objects.filter(receiver=user, status='pending')
	invites_l = []
	for invite in invites:
		invites_l.append(invite.sender.username)

	invitees = Friend.objects.filter(sender=user, status='pending')
	invitees_l = []
	for invitee in invitees:
		invitees_l.append(invitee.receiver.username)

	friends_all_status = {
        "friends": friends_l,
        "invitees": invitees_l,
        "invites": invites_l,
		}

	return friends_all_status


logger = logging.getLogger(__name__)

def my_view(request):
    logger.debug('This is a debug message')
    logger.info('This is an information message')
    logger.warning('This is a warning message')
    logger.error('This is an error message')
    logger.critical('This is a critical message')

from .consumers import Game, games_local, games_online, games_tournament_local, games_tournament_online

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
import json

@login_required
def api(request):
	text_data_json = json.loads(request.body)
	print(text_data_json['test'])
	if (request.method == 'GET'):
		user = request.user.username
		games_data = {
			'games_local': [],
			'games_online': [],
			'games_tournament_local': [],
			'games_tournament_online': [],
		}
		game:Game
		for game in games_local:
			if (game.player1 == user or game.player2 == user):
				games_data['games_local'].append(game.to_dict())
		for game in games_online:
			if (game.player1 == user or game.player2 == user):
				games_data['games_online'].append(game.to_dict())
		return JsonResponse(games_data)
	else:
		return JsonResponse({'hello':'hello'})