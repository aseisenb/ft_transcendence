# back/back/pong/forms.py
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

# This class defines a form for user registration
class RegisterForm(forms.Form):
    username = forms.CharField(max_length=25, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(required=True, widget=forms.PasswordInput)

    def clean_password(self):
        password = self.cleaned_data['password']
        # Use Django's built-in password validation
        validate_password(password)
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')

# This class defines a form for user login
class LoginForm(forms.Form):
   username=forms.CharField(max_length=25, required=True)
   password=forms.CharField(required=True, widget=forms.PasswordInput)

# This class defines a form for a local match setup
class localMatchForm(forms.Form):
   local_player2_name=forms.CharField(max_length=25, required=True) # this creates a character field for the name of the second local player
