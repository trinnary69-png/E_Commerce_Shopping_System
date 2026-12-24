from abc import ABC, abstractmethod

class User(ABC):
    def __init__(self, name, password):
        self.name = name
        self.password = password

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name cannot be empty!")
        self.__name = value

    @property
    def password(self):
        return self.__password
    
    @password.setter
    def password(self, value):
        if not value:
            raise ValueError("Password cannot be empty!")
        self.__password = value
        
    @abstractmethod
    def get_role(self):
        """Return the role of the user."""
        pass