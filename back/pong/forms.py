from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

class RegisterForm(forms.Form):
    username=forms.CharField(max_length=25, required=True)
    email=forms.EmailField(required=True)
    password=forms.CharField(required=True, widget=forms.PasswordInput)

    def clean_password(self):
        password = self.cleaned_data['password']
        # Use Django's built-in password validation
        validate_password(password)
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')

class LoginForm(forms.Form):
   username=forms.CharField(max_length=25, required=True)
   password=forms.CharField(required=True, widget=forms.PasswordInput)

class localMatchForm(forms.Form):
   local_player2_name=forms.CharField(max_length=25, required=True)
