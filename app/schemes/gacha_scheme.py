def pulls_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "user_id": str(data["user_id"]),
        "available_pulls": data["available_pulls"],
        "next_pull": data["next_pull"] 
    }

def pokemon_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "number": data["number"],
        "name": data["name"],
        "description": data["description"],
        "type": data["type"]
    }
