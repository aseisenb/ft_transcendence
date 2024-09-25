from django.apps import AppConfig


class DoublefaConfig(AppConfig):
	name = 'doubleFa'
    
	def ready(self):
		import doubleFa.signals

# Defines the configuration for the doubleFa app. 
# The 'ready' method ensures that the signals module is imported, which sets up signal handlers for the app