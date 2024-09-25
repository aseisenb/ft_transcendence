# Определяет, как сохранять коды. Defines the Code model, which stores the verification code and associates it with a UserProfile via a one-to-one relationship
# The save method generates a random 5-digit code each time a Code object is saved. This code is then stored in the number field
# The Code class inherits from models.Model, which is the standard way to define a database model in Django.
# OneToOneField links each Code instance to a specific user profile, which is common in Django applications to ensure that each user can have a unique verification code
from django.db import models
from pong.models import UserProfile
import random

class Code(models.Model):
	number = models.CharField(max_length=5, blank=True)
	user = models.OneToOneField(UserProfile, on_delete=models.CASCADE)

	def __str__(self):
		return self.number
	
	def save(self, *args, **kwargs):
		number_list = [x for x in range(10)]
		code_items = []
		for i in range(5):
			num = random.choice(number_list)
			code_items.append(num)
		code_string = ''.join(str(item) for item in code_items)
		self.number = code_string
		super().save(*args, **kwargs)