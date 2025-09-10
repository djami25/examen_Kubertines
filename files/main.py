from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, text
import os
from urllib.parse import quote_plus

server = FastAPI(title="User API")

# Read DB connection info from environment variables
mysql_host = os.getenv("MYSQL_HOST", "127.0.0.1")
mysql_port = os.getenv("MYSQL_PORT", "3306")
mysql_user = os.getenv("MYSQL_USER", "root")
mysql_password = os.getenv("MYSQL_PASSWORD", "")
database_name = os.getenv("MYSQL_DATABASE", "Main")

# Quote the password safely for the URL
mysql_password_quoted = quote_plus(mysql_password)

# SQLAlchemy URL (mysqlclient / mysqldb)
connection_url = f"mysql+mysqldb://{mysql_user}:{mysql_password_quoted}@{mysql_host}:{mysql_port}/{database_name}"

# Create engine
mysql_engine = create_engine(connection_url, pool_pre_ping=True)

class User(BaseModel):
    user_id: int = 0
    username: str = "daniel"
    email: str = "daniel@datascientest.com"

@server.get('/status')
async def get_status():
    """Return a simple status JSON"""
    return {"status": 1}

@server.get('/users')
async def get_users():
    with mysql_engine.connect() as connection:
        results = connection.execute(text('SELECT id, username, email FROM Users;'))
        rows = results.fetchall()

    users = [
        User(user_id=row[0], username=row[1], email=row[2])
        for row in rows
    ]
    return users

@server.get('/users/{user_id}', response_model=User)
async def get_user(user_id: int):
    with mysql_engine.connect() as connection:
        results = connection.execute(
            text('SELECT id, username, email FROM Users WHERE id = :id;'), {'id': user_id}
        )
        row = results.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail='Unknown User ID')
    return User(user_id=row[0], username=row[1], email=row[2])
