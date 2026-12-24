""""THEOUN Somphors"""
from user import User
class Admin(User):
    def __init__(self, username, password):
        super().__init__(username, password)
    @property
    def username(self):
        return self.name

    def login(self, username, password):
        return self.username == username and self.password == password
    
    def get_role(self):
        return "Admin"

