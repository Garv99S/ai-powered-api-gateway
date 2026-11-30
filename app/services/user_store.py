class UserStore:
    """
    Temporary in-memory user repository.

    This will be replaced with persistent storage
    during the Redis integration stage.
    """

    def __init__(self):
        self.users = {}

    def get_user(self, username: str):
        return self.users.get(username)

    def create_user(self, username: str, hashed_password: str):
        if username in self.users:
            return None

        user = {"username": username, "hashed_password": hashed_password}

        self.users[username] = user

        return user


user_store = UserStore()
