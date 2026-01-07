import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from helpers.users_helper import verify_token
from models.users_model import User
from helpers.your_pokemons_helper import search_your_pokemons
from schemes.your_pokemons_scheme import get_pokemon_scheme
from services.database import your_pokemons
from bson import ObjectId

router = APIRouter(tags=["Your Pokemons"])

@router.get("/your_pokemons", status_code=status.HTTP_202_ACCEPTED)
async def get_your_pokemons(user: User = Depends(verify_token)):
    search = await search_your_pokemons("user_id", ObjectId(user.id))
    if search is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error")
    return search

@router.get("/your_pokemons/", status_code=status.HTTP_202_ACCEPTED)
@router.get("/your_pokemons/{name}", status_code=status.HTTP_202_ACCEPTED)
async def get_pokemon(name: str, user: User = Depends(verify_token)):
    search_your_pokemon = await your_pokemons.find_one({"user_id": ObjectId(user.id),"pokemons": {"$elemMatch": {"name": name}}}, {"pokemons.$": 1})
    if search_your_pokemon is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No Pokémon with this name was found: {name}")
    return get_pokemon_scheme(search_your_pokemon)