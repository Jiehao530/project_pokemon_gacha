import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from models.users_model import User
from helpers.users_helper import verify_token
from services.database import pulls_collection
from helpers.gacha_helper import search_pulls, search_pokemon
from datetime import datetime, timedelta
from bson import ObjectId
from helpers.your_pokemons_helper import insert_pokemon
import random


router = APIRouter(tags=["Gacha"])

@router.get("/gacha/pulls", status_code=status.HTTP_200_OK)
async def check_available_pulls(user: User = Depends(verify_token)):
    your_pulls = await search_pulls("user_id", ObjectId(user.id))
    if your_pulls is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error displaying your pulls") 
    
    if your_pulls.available_pulls == 0:
        if your_pulls.next_pull < datetime.utcnow():
            update_data = {"available_pulls": your_pulls.available_pulls + 1, "next_pull": your_pulls.next_pull + timedelta(hours=1)}
            update_available_pulls = await pulls_collection.update_one({"user_id": ObjectId(user.id)}, {"$set": update_data})
            if update_available_pulls.modified_count == 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error update your pulls")
            search = await search_pulls("user_id", ObjectId(user.id))
            return search
        else:
            return your_pulls
    elif your_pulls.available_pulls == 1:
        if your_pulls.next_pull < datetime.utcnow():
            update_data = {"available_pulls": your_pulls.available_pulls + 1, "next_pull": "You have reached the maximum number of accumulated pulls"}
            update_available_pulls = await pulls_collection.update_one({"user_id": ObjectId(user.id)}, {"$set": update_data})
            if update_available_pulls.modified_count == 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error update your pulls")
            search = await search_pulls("user_id", ObjectId(user.id))
            return search
        else:
            return your_pulls
    else:
        return your_pulls

@router.get("/gacha/roll", status_code=status.HTTP_200_OK)
async def get_pokemon(user: User = Depends(verify_token)):
    your_pulls = await search_pulls("user_id", ObjectId(user.id))
    spend_a_pull = your_pulls.available_pulls - 1
    if your_pulls.available_pulls == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You haven't available roll")
        
    if your_pulls.available_pulls == 2:
        update_data = {"available_pulls": spend_a_pull, "next_pull": datetime.utcnow() + timedelta(hours=1)}
        update = await pulls_collection.update_one({"user_id": ObjectId(user.id)}, {"$set": update_data})
        if update.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error when performing a roll")
    else:
        update_data = {"available_pulls": spend_a_pull}
        update = await pulls_collection.update_one({"user_id": ObjectId(user.id)}, {"$set": update_data})
        if update.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error when performing a roll")

    pokemon_number = random.randint(1,151)
    pokemon = await search_pokemon("number", pokemon_number)
    await insert_pokemon(pokemon, user.id, user.username)
    return pokemon

    

 