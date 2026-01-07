from pydantic import BaseModel
from typing import List, Dict

class YourPokemons(BaseModel):
    id: str
    user_id: str
    username: str
    pokemons: List[Dict]

