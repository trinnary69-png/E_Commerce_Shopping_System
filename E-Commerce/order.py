"""TRIN Nary"""
import csv
from pathlib import Path
from cart import Cart
from payment import Payment
from promotion import Promotion

order_file = Path(__file__).parent / "data" / "order.csv"

class Order:
    
    def __init__(self, order_id, customer_email, products, subtotal, discount_rate=0):
        self.__order_id = str(order_id)
        self.__customer_email = customer_email
        self.__products = products
        self.__subtotal = float(subtotal)

        self.__discount_rate = float(discount_rate)

        if self.__subtotal <0:
            raise ValueError("Subtotal cannot be negative!")

        if not 0 <= self.__discount_rate <= 100:
            raise ValueError("Discount rate must be between 0 and 100!")

        self.__payment = Payment(self.__subtotal, self.__discount_rate)
        self.__tax = self.__payment.tax
        self.__total_amount = self.__payment.total_amount

    @property
    def order_id(self):
        return self.__order_id
    
    @property
    def customer_email(self):
        return self.__customer_email
    
    @customer_email.setter
    def customer_email(self, value):
        self.__customer_email = value

    @property
    def products(self):
        return self.__products
    
    @property
    def subtotal(self):
        return self.__subtotal
    
    @property
    def discount_rate(self):
        return self.__discount_rate

    @property
    def payment(self):
        return self.__payment

    @payment.setter
    def payment(self, value):
        if not isinstance(value, Payment):
            raise TypeError("Payment must be a Payment object!")

        self.__payment = value
        self.__tax = value.tax
        self.__total_amount = value.total_amount

    @property
    def tax(self):
        return self.__tax

    @property
    def total_amount(self):
        return self.__total_amount
    
    @staticmethod
    def place_order(customer, products, shopping_carts, orders, promotions):
        print("\n ======== Place Order ========")
        cart = shopping_carts.get(customer.email, [])
        if not cart:
            print("Your shopping cart is empty!")
            return
        total = 0
        print(f"{'ID':<10}{'Product':<20}{'Price':<12}{'Quantity':<10}{'Subtotal'}")
        print("-"*70)

        for item in cart:
            product = item["product"]
            quantity = item["quantity"]
            subtotal = product.price * quantity
            total += subtotal

            print(
                f"{product.product_id:<10}"
                f"{product.name:<20}"
                f"${product.price:<12.2f}"
                f"{quantity:<10}"
                f"${subtotal:.2f}"
            )
        print("-"*70)

        for item in cart:
            product = item["product"]
            if item["quantity"] > product.quantity:
                print("Not enough stock for product: ", product.name)
                return
                    
        confirm = input("\n Do you confirm the order? (Yes/No): ").strip().lower()

        if confirm not in ("yes", "y"):
            print("Order cancelled!")
            return
        print("Order cofirmed!")

        for item in cart:
            product = item["product"]
            if item["quantity"] > product.quantity:
                print("Not enough stock for product: ", product.name)
                return
            
        order_id = max(
            (int(order.order_id) for order in orders), 
            default=0
        ) + 1

        # Check for active promotion
        active_promotion = Promotion.get_active_promotion(promotions)

        if active_promotion:
            discount_rate = active_promotion.discount_rate
            print(f"\nPromotion applied: {active_promotion.name}")
            print(f"Discount: {discount_rate}%")
        else:
            discount_rate = 0
            print("\nNo active promotion.")

        order = Order(
            order_id,
            customer.email,
            list(cart),
            total,
            discount_rate
        )
        order.payment.display_payment()
        
        orders.append(order)

        for item in cart:
            product = item["product"]
            product.quantity -= item["quantity"]

        from product import Product
        Product.save_products(products)

        shopping_carts[customer.email] = []
        Cart.save_cart(shopping_carts)
        Order.save_orders(orders)

        print("\n Order placed successfully!")
        print("Order ID: ", order_id)

    def display_order(self):

        print(f"\n Order ID : {self.order_id}")
        print(f"Customer    : {self.customer_email}")

        print("-"*70)
        print(f"{'ID':<10}{'Product':<20}{'Price':<12}{'Quantity':<10}{'Subtotal'}")
        print("-"*70)
        for item in self.products:
            product = item["product"]
            quantity = item["quantity"]
            subtotal = product.price * quantity
            print(
                f"{product.product_id:<10}"
                f"{product.name:<20}"
                f"${product.price:<12.2f}"
                f"{quantity:<10}"
                f"${subtotal:<.2f}"
            )

        print("-"*70)
        self.payment.display_payment()

    @staticmethod
    def view_orders(customer, orders):
        print("\n ======== My Orders ========")
        found = False
        for o in orders:      #o is an order object
            if o.customer_email == customer.email:
                o.display_order()
                found = True
        if not found:
            print("You don't have any orders yet!")

    @staticmethod
    def view_all_orders(orders):
        print("\n ======== All Orders ========")
        if not orders:
            print("No orders found!")
            return
        for o in orders:
            o.display_order()

    @staticmethod
    def save_orders(orders):
        order_file.parent.mkdir(parents=True, exist_ok=True)
        fieldnames  = [
            "order_id",
            "customer_email",
            "product_id",
            "product_name",
            "price",
            "quantity",
            "discount_rate",
            "discount",
            "subtotal",
            "tax",
            "total_amount"
        ]
        with open(order_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for o in orders:
                for item in o.products:
                    product = item["product"]
                    quantity = item["quantity"]

                    writer.writerow({
                        "order_id": o.order_id,
                        "customer_email": o.customer_email,
                        "product_id": product.product_id,
                        "product_name": product.name,
                        "price": product.price,
                        "quantity": quantity,
                        "discount_rate": o.discount_rate,
                        "discount": o.payment.discount,
                        "subtotal": o.subtotal,
                        "tax": o.tax,
                        "total_amount": o.total_amount
                    })
        print("Orders saved successfully!")

    @staticmethod
    def load_orders(products):
        orders = []

        if not order_file.exists():
            return orders

        product_dict = {
            product.product_id: product
            for product in products
        }

        order_data = {}

        try:
            with open(order_file, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for r in reader:
                    try:
                        order_id = r["order_id"]
                        customer_email = r["customer_email"]
                        product_id = r["product_id"]

                        product = product_dict.get(product_id)

                        if product is None:
                            continue

                        quantity = int(r["quantity"])
                        discount_rate = float(r.get("discount_rate") or 0)

                        if quantity <= 0 or not 0 <= discount_rate <= 100:
                            continue

                    except (ValueError, TypeError, KeyError):
                        continue

                    if order_id not in order_data:
                        order_data[order_id] = {
                            "customer_email": customer_email,
                            "products": [],
                            "subtotal": 0,
                            "discount_rate": discount_rate
                        }

                    order_data[order_id]["products"].append({
                        "product": product,
                        "quantity": quantity
                    })

                    order_data[order_id]["subtotal"] += product.price * quantity

        except (OSError, csv.Error) as e:
            print(f"Error loading orders: {e}")
            return orders

        for order_id, data in order_data.items():
            try:
                order = Order(
                    order_id,
                    data["customer_email"],
                    data["products"],
                    data["subtotal"],
                    data["discount_rate"]
                )
                orders.append(order)

            except (ValueError, TypeError):
                continue

        return orders
    
    @staticmethod
    def cancel_order(customer, products, orders):
        print("\n========== CANCEL ORDER ==========")
        customer_orders = [
            order for order in orders
            if order.customer_email == customer.email
        ]

        if not customer_orders:
            print("You don't have any orders to cancel!")
            return

        print("\nYour Orders:")
        for order in customer_orders:
            print(f"\nOrder ID: {order.order_id}")
            order.display_order()

        order_id = input("Enter Order ID to cancel: ").strip()

        for order in customer_orders:
            if str(order.order_id) == order_id:
                confirm = input(
                    "Are you sure you want to cancel? (yes/no): "
                ).strip().lower()

                if confirm not in ("yes", "y"):
                    print("Cancellation cancelled!")
                    return
                
                # Restore product stock
                for item in order.products:
                    product = item["product"]
                    product.quantity += item["quantity"]

                # Remove order
                orders.remove(order)
                # Save updated data
                from product import Product
                Product.save_products(products)
                Order.save_orders(orders)

                print("Order cancelled successfully!")
                print("Product stock has been restored!")
                return

        print("Order ID not found!")