from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserInput(BaseModel):
    username: str
    password: str
    email: EmailStr

class User(UserInput):
    id: str
    created_date: datetime
    last_login: datetime