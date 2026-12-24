"""THORN Thoueykakrona"""
import csv
from pathlib import Path

file_path = Path(__file__).parent / "data" / "products.csv"

class Product:
    def __init__(self, product_id, name, price, quantity, category, image):
        self.__product_id = str(product_id)
        self.__name = name
        self.__price = float(price)
        self.__quantity = int(quantity)

        if self.__price < 0 or self.__quantity < 0:
            raise ValueError("Price and quantity cannot be negative!")

        self.__category = category
        self.__image = image

    @property
    def product_id(self):
        return self.__product_id
    
    @property
    def name(self):
        return self.__name
    
    @name.setter
    def name(self, value):
        self.__name = value

    @property
    def price(self):
        return self.__price
    
    @price.setter
    def price(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("Price cannot be negative!")
        self.__price = value

    @property
    def quantity(self):
        return self.__quantity
    
    @quantity.setter
    def quantity(self, value):
        value = int(value)
        if value < 0:
            raise ValueError("Quantity cannot be negative!")
        self.__quantity = value

    @property
    def category(self):
        return self.__category
    
    @category.setter
    def category(self, value):
        self.__category = value

    @property
    def image(self):
        return self.__image
    
    @image.setter
    def image(self, value):
        self.__image = value

    def display_info(self):
        print(
            f"{self.product_id:<5}"
            f"{self.name:<22}"
            f"${self.price:<10.2f}"
            f"{self.quantity:<10}"
            f"{self.category}"
        )

    @staticmethod
    def load_products():
        products = []

        if not file_path.exists():
            return products

        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:

                if row.get("price") is None:
                    print("ERROR: Price column is missing!")
                    continue

                if row.get("price").strip() == "":
                    print("ERROR: Price is empty!")
                    continue

                product = Product(
                    row["product_id"],
                    row["name"],
                    row["price"],
                    row["quantity"],
                    row["category"],
                    row["image"].strip()
                )

                products.append(product)

        return products
    @staticmethod
    def save_products(products):
        file_path.parent.mkdir(parents=True, exist_ok = True)

        fieldnames = [
            "product_id",
            "name",
            "price",
            "quantity",
            "category",
            "image"
        ]

        with open(file_path, "w", newline="", encoding = "utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for product in products:
                writer.writerow({
                    "product_id": product.product_id,
                    "name": product.name,
                    "price": product.price,
                    "quantity": product.quantity,
                    "category": product.category,
                    "image": product.image
                })
        print("Product saved to CSV successfully!")

    @staticmethod
    def add_product(products):
        
        print("\n ========== Add New Products ==========")

        product_id = input("Enter product id: ")
        for product in products:
            if product.product_id == product_id:
                print("Product ID already exists!")
                return
            
        name = input("Enter product name: ")
        try:
            price = float(input("Enter product price: "))
            quantity = int(input("Enter product quantity: "))
            if price <0 or quantity < 0:
                print("Price and quantity cannot be negative!")
                return
        except ValueError:
            print("Please enter a valid price and quantity!")
            return
        
        category = input("Enter product category: ")
        image = input("Enter product image filename: ")                 #.jpg

        product = Product(
            product_id,
            name,
            price,
            quantity,
            category,
            image
        )
        products.append(product)
        Product.save_products(products)

    @staticmethod
    def search_products(products):
        print("\n ======= Search Products ========")

        keyword = input("Enter product ID, name or category: ").lower()
        found_products = []

        for product in products:
            if (keyword in product.product_id.lower()
                or keyword in product.name.lower()
                or keyword in product.category.lower()):

                found_products.append(product)

        if found_products:
            print("\n========== Search Results ==========")
            print(f"{'ID':<10}{'Product':<22}{'Price':<12}{'Stock':<10}{'Category'}")
            print("-" * 70)

            for product in found_products:
                product.display_info()

            print("-" * 70)
            print("Products found:", len(found_products))

        else:
            print("No products found!")

    @staticmethod
    def update_product(products):

        print("\n ======== Update Product ========")

        product_id = input("Enter product ID to update: ")

        # Find product
        for product in products:
            if product.product_id == product_id:
                print("\nProduct found!")
                product.display_info()

                print("\nEnter new information:")
                name = input("Enter new name: ")
                try:
                    price = float(input("Enter new price: "))
                    quantity = int(input("Enter new quantity: "))

                    if price < 0 or quantity < 0:
                        print("Price and quantity cannot be negative!")
                        return
                except ValueError:
                    print("Invalid input! Price and quantity must be numbers.")
                    return
                
                category = input("Enter new category: ")

                # Update product information
                product.name = name
                product.price = price
                product.quantity = quantity
                product.category = category

                Product.save_products(products)

                print("\nProduct updated successfully!")
                return

        print("Product ID not found!")

    @staticmethod
    def delete_product(products):

        print("\n ======== Delete Product ========")

        product_id = input("Enter product ID to delete: ")

        for product in products:
            if product.product_id == product_id:
                print("\nProduct found!")
                product.display_info()

                confirm = input("\nAre you sure you want to delete? (yes/no): ")

                if confirm.lower() == "yes":
                    products.remove(product)
                    Product.save_products(products)
                    print("\nProduct deleted successfully!")
                    return

                else:
                    print("Delete cancelled!")
                    return

        print("Product ID not found!")

    @staticmethod
    def filter_products(products):
        print("\n ======== Filter Products ========")
        category = input("Enter category to filter: ").strip().lower()
        found_products = []
        for product in products:
            if product.category.lower() == category:
                found_products.append(product)

        if not found_products:
            print("No products found in this category!")
            return

        print("\n ======== Filter Results ========")
        print(f"{'ID':<10}{'Product':<22}{'Price':<12}{'Stock':<10}{'Category'}")            
        print("-"*70)

        for product in found_products:
            product.display_info()

        print("-"*70)
        print("Products found: ", len(found_products))

    @staticmethod
    def view_inventory(products):
        print("\n =========== Inventory Management ==========")
        print(f"{'ID':<20}{'Product':<22}{'Stock':<10}{'Status'}")
        print("-"*60)

        for p in products:
            if p.quantity == 0:
                status = "Out of stock!"
            elif p.quantity <= 5:
                status = "Low stock!"
            else:
                status = "Available!"

            print(
                f"{p.product_id:<10}"
                f"{p.name:<22}"
                f"{p.quantity:<10}"
                f"{status}"
            )
        print("-"*60)

    @staticmethod
    def restock_product(products):
        print("\n ========= Restock Product =========")
        product_id = input("Enter product ID: ").strip()
        for p in products:
            if p.product_id == product_id:
                print("Product: ", p.name)
                print("Current stock: ", p.quantity)

                try:
                    quantity = int(input("Enter quantity to add: "))
                    if quantity <=0:
                        print("Quantity must be greater than 0!")
                        return
                except ValueError:
                    print("Invalid input!")
                    return 
                    
                p.quantity += quantity
                Product.save_products(products)

                print("Stock updated successfully!")
                print("New Stock: ", p.quantity)
                return
        print("Product ID doesn't found!")

    @staticmethod
    def check_low_stock(products):
        print("\n========== LOW STOCK ALERT ==========")
        found = False

        for product in products:
            if product.quantity <= 5:
                if product.quantity == 0:
                    status = "Out of Stock"
                else:
                    status = "Low Stock"

                print(
                    f"{product.product_id} - "
                    f"{product.name} - "
                    f"Stock: {product.quantity} - "
                    f"{status}"
                )
                found = True
        if not found:
            print("All products have sufficient stock!")