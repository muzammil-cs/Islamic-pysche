import os
import django
from django.contrib.auth import get_user_model

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

User = get_user_model()
email = "test@example.com"
password = "password"

if not User.objects.filter(email=email).exists():
    User.objects.create_user(email=email, password=password)
    print(f"Created user {email}")
else:
    print(f"User {email} already exists")
