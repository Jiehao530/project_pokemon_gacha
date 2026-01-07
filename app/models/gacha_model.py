from pydantic import BaseModel
from datetime import datetime
from typing import Union, List

class Pulls(BaseModel):
    id: str
    user_id: str
    available_pulls: int
    next_pull: Union[datetime, str]

class Pokemon(BaseModel):
    id: str
    number: int
    name: str
    description: str
    type: List[str]