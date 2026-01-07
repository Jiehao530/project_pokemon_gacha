from fastapi import FastAPI
from routers import users, gacha, your_pokemons

app = FastAPI()

app.include_router(users.router)
app.include_router(gacha.router)
app.include_router(your_pokemons.router)