import os 
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import user_collection
from models.users_model import User
from schemes.users_scheme import user_scheme
from datetime import datetime, timedelta
from jose import jwt, JWTError
from services.database import token_collection, pulls_collection, your_pokemons
from bson import ObjectId
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer

TOKEN_DURATION = timedelta(hours=20)
SECRET = "e3f1a8b7c9d6e4f2a1b0c3d5e7f8a9b6c4d2e0f1a3b5c7d9e6f4a2b0c1d3e5f7"
ALGORITHM = "HS256"
oauth2 = OAuth2PasswordBearer(tokenUrl="/login")


async def search_user(field: str, value):
    search = await user_collection.find_one({field: value})
    if search:
        return User(**user_scheme(search))
    else:
        return None
        
async def get_token(data: User):
    data_token = {
        "sub": data.username,
        "exp": datetime.utcnow() + TOKEN_DURATION
    }
    token = jwt.encode(data_token, SECRET, algorithm=ALGORITHM)

    await token_collection.insert_one({
        "token": token,
        "user_id": ObjectId(data.id),
        "username": data.username,
        "created_at": datetime.utcnow()
    })
    
    return token

async def verify_token(token: str = Depends(oauth2)):
    try:
        data_token = jwt.decode(token, SECRET, algorithms=ALGORITHM, options={"verify_exp": False})
        
        expire = data_token.get("exp")
        username = data_token.get("sub")

        if not expire:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        if datetime.fromtimestamp(expire) < datetime.utcnow():
            await token_collection.delete_one({"token": token})
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is expire")
        
        if not username: 
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        search = await search_user("username", username)
        if search is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        return search
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect or is expire")
        
async def username_validation(username: str):
    search = await search_user("username", username)
    if search is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return search

async def id_comparation(id_1, id_2):
    if id_1 != id_2:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You don't have permission to access this user")

async def insert_other_data(user_id: str, username: str):
    await pulls_collection.insert_one({
        "user_id": user_id,
        "available_pulls": 2,
        "next_pull": "You have reached the maximum number of accumulated pulls"
        })
    await your_pokemons.insert_one({
        "user_id": user_id,
        "username": username,
        "pokemons": []
    })

    