import os
from dotenv import load_dotenv

load_dotenv() 

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL")
    TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
    OPENDART_API_KEY = os.getenv("OPENDART_API_KEY")
