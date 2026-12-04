import os, psycopg
from dotenv import load_dotenv
load_dotenv()

def create_user(username, password):
    with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY,username VARCHAR(100) UNIQUE NOT NULL,password TEXT NOT NULL)")
        conn.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
    print("User created successfully")

username = input('Enter username: ')
password = input('Enter password: ')
create_user(username, password)