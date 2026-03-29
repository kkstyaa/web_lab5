import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'secret-key-123456789')
    #ПОДКЛЮЧЕНИЕ К БД (указываю адрес)
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://postgres:1234@localhost:5433/lab4_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False