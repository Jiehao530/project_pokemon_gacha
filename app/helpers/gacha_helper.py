import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import pulls_collection, pokemon_database_collection
from models.gacha_model import Pulls, Pokemon
from schemes.gacha_scheme import pulls_scheme, pokemon_scheme

async def search_pulls(field: str, value):
    search = await pulls_collection.find_one({field: value})
    if search: 
        return Pulls(**pulls_scheme(search))
    else:
        return None

async def search_pokemon(field: str, value):
    search = await pokemon_database_collection.find_one({field: value})
    if search:
        return Pokemon(**pokemon_scheme(search))
    else:
        return None