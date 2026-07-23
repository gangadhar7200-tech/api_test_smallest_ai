from .base_client import BaseAPIClient


class UsersClient(BaseAPIClient):
    def create_user(self, payload: dict):
        return self.post("/users", data=payload)

    def get_user(self, user_id: int):
        return self.get(f"/users/{user_id}")
