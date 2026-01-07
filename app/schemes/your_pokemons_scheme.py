def your_pokemon_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "user_id": str(data["user_id"]),
        "pokemons": data["pokemons"]
    }

def get_pokemon_scheme(data) -> dict:
    return {
        "pokemon": data["pokemons"]
    }

