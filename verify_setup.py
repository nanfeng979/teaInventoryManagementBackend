import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tea_backend.settings')
django.setup()

from django.test import Client
from django.urls import reverse, resolve

def verify():
    print(f"ROOT_URLCONF: {settings.ROOT_URLCONF}")
    c = Client()
    try:
        # Check Admin
        resp_admin = c.get('/admin/login/')
        print(f"Admin Status: {resp_admin.status_code}")

        # Check Health
        path = '/api/health/'
        print(f"Testing path: {path}")
        try:
            match = resolve(path)
            print(f"Resolved to: {match.func.__name__} in {match.func.__module__}")
        except Exception as e:
            print(f"Resolution failed: {e}")

        response = c.get(path)
        print(f"Health Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Health Content: {response.content.decode('utf-8')}")
            print("SUCCESS: Backend is set up and strictly working.")
        else:
            print("FAILURE: Endpoint returned unexpected status.")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == '__main__':
    verify()
