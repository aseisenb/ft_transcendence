# Handles the 2FA verification process:
# Обрабатывает логику проверки кода. Initial Request: If the request method is not POST (i.e., the user is loading the verification page for the first time), it sends the verification code to the user’s email using the send_email function.
# Code Verification: When the form is submitted, it checks if the provided code matches the one associated with the user. If valid, the user is logged in and redirected to the home page.
# The verify_view function is structured as a Django view, which handles HTTP requests and responses. It uses standard practices such as rendering templates and processing form submissions.
from django.shortcuts import render, redirect
from pong.models import UserProfile
from back.send_email import send_email
from .forms import CodeForm
from django.contrib.auth import login
from django.contrib import messages

def verify_view(request):
	# 1. Initialize the verification form with POST data if available
	form = CodeForm(request.POST or None)
	
	# 2. Get the user ID from the session
	id = request.session.get('id')
	
	# 3. Check if the user ID exists (meaning the user is trying to verify)
	if id:
		# 4. Retrieve the user's profile from the database using the ID
		user = UserProfile.objects.get(id=id)
		# 5. Get the verification code for this user
		code_obj = user.code
		# 6. Format the string to include the username and code (for debugging)
		code_user = f"{user.username}: {user.code}"
		# 7. If the request is not a POST (meaning the page is loading for the first time)
		if not request.POST:
			# 8. Print the code to the console (for debugging, can be removed later)
			print(code_user)
			
			# 9. Send the verification code to the user's email
			send_email(code_user, user.email)
		# 10. Check if the form has been submitted and is valid
		if form.is_valid():
			# 11. Get the code entered by the user from the form
			code = form.cleaned_data.get('number')
			# 12. Compare the entered code with the one stored in the database
			if str(code_obj) == code:
				# 13. Save the user's code
				code_obj.save()
				# 14. Log the user in if the codes match
				login(request, user)
				# 15. Show a success message to the user
				messages.success(request, 'You are now logged in!')
				# 16. Redirect the user to the home page
				return redirect('home')
	# 17. Render the verification page and pass the form to it
	return render(request, 'verify.html', {'form': form})
