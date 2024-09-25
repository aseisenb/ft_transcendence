# Позволяет управлять кодами через административный интерфейс.
# Registers the Code model with the Django admin interface, allowing to manage verification codes via the Django admin panel
# Django’s built-in admin interface
from django.contrib import admin
from .models import Code

admin.site.register(Code)
