#!/usr/bin/env python
"""
Script to create a test superuser for development.
Usage: python create_test_user.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User

# Test user credentials
username = 'admin'
email = 'admin@test.com'
password = 'admin123'

# Create user if doesn't exist
if User.objects.filter(username=username).exists():
    print(f"✓ User '{username}' already exists")
    user = User.objects.get(username=username)
else:
    user = User.objects.create_superuser(username, email, password)
    print(f"✓ Superuser created successfully!")

print(f"""
=====================================
TEST USER CREDENTIALS
=====================================
Username: {username}
Email:    {email}
Password: {password}
=====================================
""")
