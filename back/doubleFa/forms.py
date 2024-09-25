# Создает форму для ввода кода. Defines a form for entering the verification code. 
# The CodeForm uses the Code model and provides a field for the user to input the code sent to their email

from django import forms
from .models import Code

# Defines the CodeForm class that inherits from forms.ModelForm
class CodeForm(forms.ModelForm):
	# Defines a CharField(text input field) for the verification code input
	number = forms.CharField(label='code', help_text='Enter email verification code')
	# This is a nested class used to define metadata for the form
	class Meta:
		# Specifies that this form is associated with the Code model
		model = Code
		# Includes only the 'number' field in the form
		fields = ('number',)