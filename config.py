from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")
    SQLALCHEMY_DATABASE_URI = "sqlite:///tic_tac_toe.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
