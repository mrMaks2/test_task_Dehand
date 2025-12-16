from decouple import config
import os

class Config:
    TELEGRAM_BOT_TOKEN = config('TELEGRAM_BOT_TOKEN')
    
    DJANGO_API_URL = 'http://backend:8000/api'
    
    DJANGO_API_URLS = [
        'http://backend:8000/api',
    ]
    
    API_TIMEOUT = 30
    API_RETRIES = 3

config = Config()