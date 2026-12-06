import os

class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "clinic_system")
    PORT = int(os.getenv("PORT", 5004))
    DEBUG = os.getenv("DEBUG", "True") == "True"