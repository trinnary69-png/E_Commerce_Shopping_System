"""TOM Somary"""
import csv
from pathlib import Path

cart_file = Path(__file__).parent / "data" / "carts.csv"
class Cart:
    def __init__(self, customer, products, shopping_carts):
        self.__customer = customer
        self.__products = products
        self.__shopping_carts = shopping_carts

    @property
    def customer(self):
        return self.__customer
    @property
    def products(self):
        return self.__products
    @property
    def shopping_carts(self):
        return self.__shopping_carts

    # Add product to cart
    def add_to_cart(self):
        print("\n ======== Add to Shopping Cart ========")
        product_id = input("Enter product ID: ").strip()
        # Find product
        for product in self.products:
            if product.product_id == product_id:
                try:
                    quantity = int(input("Enter quantity: "))

                except ValueError:
                    print("Please enter a valid number!")
                    return

                # Check stock
                if quantity <= 0:
                    print("Quantity must be greater than zero!")
                    return

                cart = self.shopping_carts.setdefault(
                    self.customer.email, []
                )
                # Check existing quantity in cart
                for item in cart:
                    if item["product"].product_id == product_id:
                        if item["quantity"] + quantity > product.quantity:
                            print("Not enough stock!")
                            return

                        item["quantity"] += quantity
                        self.save_cart(self.shopping_carts)
                        print("Product quantity updated in cart!")
                        return

                if quantity > product.quantity:
                    print("Not enough stock!")
                    return

                cart.append({
                    "product": product,
                    "quantity": quantity
                })
                self.save_cart(self.shopping_carts)

                print("Product added to cart successfully!")
                return

        print("Product ID not found!")

    # View shopping cart
    def view_cart(self):

        print("\n ======== My Shopping Cart ========")

        cart = self.shopping_carts.get(self.customer.email, [])

        if not cart:
            print("Your shopping cart is empty!")
            return

        print(f"{'ID':<10}{'Product':<20}{'Price':<12}{'Quantity':<10}{'Subtotal'}")
        print("-" * 70)

        total = 0.0

        for item in cart:

            product = item["product"]
            quantity = item["quantity"]
            subtotal = product.price * quantity
            total += subtotal

            print(
                f"{product.product_id:<10}"
                f"{product.name:<20}"
                f"${product.price:<11.2f}"
                f"{quantity:<10}"
                f"${subtotal:.2f}"
            )
        print("-" * 70)
        print(f"Total: ${total:.2f}")

    def remove_from_cart(self):
        print("\n ======== Remove Product from Cart ========")

        cart = self.shopping_carts.get(self.customer.email, [])

        if not cart:
            print("Your shopping cart is empty!")
            return

        product_id = input("Enter product ID to remove: ").strip()

        for item in cart:
            if item["product"].product_id == product_id:
                cart.remove(item)
                self.save_cart(self.shopping_carts)
                print("Product removed from cart!")
                return
            
        print("Product not found in cart!")

    @staticmethod
    def save_cart(shopping_carts):
        cart_file.parent.mkdir(parents=True, exist_ok=True)
        with open(cart_file, "w", newline="", encoding="utf-8") as file:
            fieldnames = ["customer_email", "product_id", "quantity"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for customer_email, items in shopping_carts.items():
                for item in items:
                    product = item["product"]
                    quantity = item["quantity"]
                    writer.writerow({
                        "customer_email": customer_email,
                        "product_id": product.product_id,
                        "quantity": quantity
                    })
        print("Shopping cart saved successfully!")
    @staticmethod
    def load_cart(products):
        shopping_carts = {}

        if not cart_file.exists():
            return shopping_carts
        
        product_dict = {
            product.product_id: product
            for product in products
        }
        try:
            with open(cart_file, "r", newline="", encoding= "utf-8") as file:
                reader = csv.DictReader(file)

                for r in reader:
                    try:
                        email = r["customer_email"]
                        product_id = r["product_id"]
                        quantity = int(r["quantity"])

                        product = product_dict.get(product_id)

                        if product is None or quantity <= 0:
                            continue

                        shopping_carts.setdefault(email, []).append({
                            "product": product,
                            "quantity": quantity
                        })
                    except (ValueError, TypeError, KeyError):
                        continue
        except (OSError, csv.Error) as e:
            print(f"Error loading cart: {e}")
            
        return shopping_carts