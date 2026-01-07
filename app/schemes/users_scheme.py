def user_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "username": data["username"],
        "password": data["password"],
        "email": data["email"],
        "created_date": data["created_date"],
        "last_login": data["last_login"]
    }

def user_scheme_visual(data) -> dict:
    return {
        "id": data["id"],
        "username": data["username"],
        "password": "********",
        "email": data["email"],
        "created_date": data["created_date"],
        "last_login": data["last_login"]
    }
