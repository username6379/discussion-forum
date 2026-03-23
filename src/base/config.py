import os
from datetime import timedelta


class Config:
    SECRET_KEY = 'very_secret_key'
    DATABASE_URL = 'mysql+asyncmy://root:root@database:3306/db'
    AUTHENTICATION_ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)
    AUTHENTICATION_REFRESH_TOKEN_LIFETIME = timedelta(days=7)
    REDIS_CONNECTION_ARGS = {
        'host': 'redis-storage',
        'port': 6379,
        'db': 0
    }
    MAILGUN_API_KEY = os.getenv('MAILGUN_API_KEY')
    MAILGUN_DOMAIN = os.getenv('MAILGUN_DOMAIN')