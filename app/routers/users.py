import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from models.users_model import UserInput, User
from services.database import user_collection
from helpers.users_helper import search_user, get_token, verify_token, username_validation, id_comparation, insert_other_data
from schemes.users_scheme import user_scheme_visual
from passlib.context import CryptContext
from datetime import datetime
from bson import ObjectId
import json
router = APIRouter(tags=["User"])
crypt = CryptContext(schemes=["bcrypt"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup_user(new_user: UserInput):
    if await search_user("email", new_user.email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This email has been used")
    if await search_user("username", new_user.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This username has been used")

    new_user_dict = dict(new_user)
    new_user_dict["password"] = crypt.hash(new_user.password)
    new_user_dict["created_date"] = datetime.utcnow()
    new_user_dict["last_login"] = datetime.utcnow()

    user = await user_collection.insert_one(new_user_dict)
    id = user.inserted_id
    await insert_other_data(id, new_user.username)
    search = await search_user("_id", ObjectId(id))
    if search is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error creating user")
    return search

@router.post("/login", status_code=status.HTTP_202_ACCEPTED)
async def login_user(username_password: OAuth2PasswordRequestForm = Depends()):
    username = username_password.username
    password = username_password.password
    if not username or not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Enter your username or password")
    
    user = await search_user("username", username_password.username)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This user don't exist")
    if not crypt.verify(username_password.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The password is incorrect")

    try:  
        await user_collection.update_one({"_id": ObjectId(user.id)}, {"$set": {"last_login": datetime.utcnow()}})
    except Exception as error:
        print(error)

    token = await get_token(user)
    return {"token_type": "Bearer", "token": token}

@router.get("/user/{username}", status_code=status.HTTP_202_ACCEPTED)
async def get_user(username: str, user: User = Depends(verify_token)):
    user_existing = await username_validation(username)
    await id_comparation(user_existing.id, user.id)

    return user_scheme_visual(dict(user))

@router.patch("/user/{username}", status_code=status.HTTP_202_ACCEPTED)
async def update_user(username: str, new_data: UserInput, current_user: User = Depends(verify_token)):
    user_existing= await username_validation(username)
    await id_comparation(user_existing.id, current_user.id)

    new_data_dict = dict(new_data)

    email_testing = await user_collection.find_one({"email": new_data.email, "_id": {"$ne": ObjectId(current_user.id)}})
    if email_testing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This email has been used")
    username_testing = await user_collection.find_one({"username": new_data.username, "_id": {"$ne": ObjectId(current_user.id)}})
    if username_testing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This username has been used")
    password_testing = crypt.verify(new_data.password, current_user.password)
    if password_testing:
        del new_data_dict["password"]
    else:
        new_password_crypt = crypt.hash(new_data.password)
        new_data_dict["password"] = new_password_crypt

    update = await user_collection.update_one({"_id": ObjectId(current_user.id)}, {"$set": new_data_dict})
    if update.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The user couldn't be updated")
    return {"detail": "The user has been successfully updated"}

@router.delete("/user/{username}", status_code=status.HTTP_200_OK)
async def delete_user(username: str, user: User = Depends(verify_token)):
    user_existing = await username_validation(username)
    await id_comparation(user_existing.id, user.id)

    delete = await user_collection.delete_one({"username": user.username, "_id": ObjectId(user.id)})
    if delete.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The user couldn't be deleted")
    return {"detail": f"User {username} has been successfully deleted"}