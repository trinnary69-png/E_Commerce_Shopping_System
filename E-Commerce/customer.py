
"""TOM Somary"""
import csv
from pathlib import Path
from user import User

cus_file = Path(__file__).parent / "data" / "customer.csv"

class Customer(User):
    def __init__(self, customer_id, name, email, password):
        super().__init__(name, password)
        self.__customer_id = customer_id
        self.email = email
    #Encapsutation
    @property
    def customer_id(self):
        return self.__customer_id
    @property
    def email(self):
        return self.__email
    @email.setter
    def email(self, value):
        if "@" not in value:
            raise ValueError("Invalid email address!")
        self.__email = value
    
    def get_role(self):
        return "Customer"

    def view_profile(self):
        print("Customer ID:", self.customer_id)
        print("Name:", self.name)
        print("Email:", self.email)

    def update_profile(self, name, email):
        if not name.strip():
            raise ValueError("Name cannot be empty!")

        if "@" not in email:
            raise ValueError("Invalid email address!")
        
        self.name = name
        self.email = email
        print("Profile updated successfully!")

    @staticmethod
    def save_customers(customers):
        cus_file.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = [
            "customer_id",
            "name",
            "email",
            "password"
        ]

        with open(cus_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for c in customers:
                writer.writerow({
                    "customer_id": c.customer_id,
                    "name": c.name,
                    "email": c.email,
                    "password": c.password
                })
        print("Customers saved successfully!")

    @staticmethod
    def load_customers():
        cus =[]

        if not cus_file.exists():
            return cus
        with open(cus_file, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for r in reader:
                try:    
                    customer = Customer(
                        r["customer_id"],
                        r["name"],
                        r["email"],
                        r["password"]
                    )
                    cus.append(customer)

                except (ValueError, TypeError, KeyError):
                    print("Invalid customer data.")
                    continue
        return cus
    