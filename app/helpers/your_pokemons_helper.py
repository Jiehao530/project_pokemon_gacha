import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import HTTPException, status
from services.database import your_pokemons
from schemes.your_pokemons_scheme import your_pokemon_scheme
from models.your_pokemons_model import YourPokemons
from models.gacha_model import Pokemon
from bson import ObjectId

async def search_your_pokemons(field: str, value):
    search = await your_pokemons.find_one({field: value})
    if search:
        return your_pokemon_scheme(search)
    else:
        return None

async def insert_pokemon(pokemon: Pokemon, user_id: str, username: str):
    search = await search_your_pokemons("user_id", ObjectId(user_id))

    for my_pokemon in search["pokemons"]:
        if my_pokemon["name"] == pokemon.name:
            update = await your_pokemons.update_one({"user_id": ObjectId(user_id)}, {"$inc": {"pokemons.$[elem].quantity": 1}}, array_filters=[{"elem.name": pokemon.name}])
            if update.modified_count == 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Update Error")
            return pokemon

    dict_pokemon = dict(pokemon)
    dict_pokemon["trainer"] = username
    dict_pokemon["quantity"] = 1
    insert_new_pokemon = await your_pokemons.update_one({"user_id": ObjectId(user_id)}, {"$push": {"pokemons": dict_pokemon}})
    if insert_new_pokemon.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Update Error")
    return pokemon
