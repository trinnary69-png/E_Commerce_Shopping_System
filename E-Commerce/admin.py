""""THEOUN Somphors"""
class Admin:
    def __init__(self, username, password):
        self.username = username
        self.password = password

    def login(self, username, password):
        if self.username == username and self.password == password:
            print("Admin login successfully!")
            return True
        else:
            print("Invalid username or password!")
            return False