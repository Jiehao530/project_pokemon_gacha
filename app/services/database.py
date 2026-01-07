import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv("../.env")
MONGO_CONNECTION = os.getenv("MONGO_URI")

client = AsyncIOMotorClient(MONGO_CONNECTION)["pokemon_gacha_database"]
user_collection = client["users"]
token_collection = client["tokens"]
pokemon_database_collection = client["pokemon"]
pulls_collection = client["pulls"]
your_pokemons = client["your_pokemons"]
