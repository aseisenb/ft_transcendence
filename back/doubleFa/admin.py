from django.contrib import admin
from .models import Code

admin.site.register(Code)

# Registers the Code model with the Django admin interface, allowing to manage verification codes via the Django admin panel
# Позволяет управлять кодами через административный интерфейс