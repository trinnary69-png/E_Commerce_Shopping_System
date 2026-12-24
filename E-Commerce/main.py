""""THEOUN Somphors"""
from customer import Customer
from admin import Admin
from product import Product
from cart import Cart
from order import Order
from promotion import Promotion

admin = Admin("admin", "12345")

products = Product.load_products()
shopping_carts = Cart.load_cart(products)          
customers = Customer.load_customers()
orders = Order.load_orders(products)
promotions = Promotion.load_promotions()

def register_customer():
    print("\n ******** Customer Register *******")

    customer_id = len(customers) + 1
    name = input("Enter your name: ")
    email = input("Enter your email: ")
    password = input("Enter your password: ")

    #check duplicate email
    for customer in customers:
        if customer.email == email:
            print("Email already exists!")
            return
    try:
        customer = Customer(customer_id, name, email, password)
        customers.append(customer)
        Customer.save_customers(customers)
        print("Registration successfully!")
    except ValueError as e:
        print("Registration failed:", e)
    
def login_customer():
    print("\n ====== Customer Login ======")

    email = input("Enter your email: ")
    password = input("Enter your password: ")

    for customer in customers:
        if customer.email == email and customer.password == password:
            print("Login Successfully!")
            print("Welcome,",customer.name)
            return customer

    print("Invalid email or password!")
    return None

def inventory_menu(products):
    while True:
        print("\n========== INVENTORY MANAGEMENT ==========")
        print("1. View Inventory")
        print("2. Restock Products")
        print("3. Check Low Stock")
        print("4. Back to Admin Dashboard")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            Product.view_inventory(products)
        elif choice == "2":
            Product.restock_product(products)
        elif choice == "3":
            Product.check_low_stock(products)
        elif choice == "4":
            print("Back to Admin Dashboard!")
            break

        else:
            print("Invalid choice! Please try again.")

def promotion_menu(promotions):
    while True:
        print("\n========== PROMOTION MANAGEMENT ==========")
        print("1. Add Promotion")
        print("2. View Promotions")
        print("3. Back to Admin Dashboard")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            promotion_id = input("Enter Promotion ID: ")

            for p in promotions:
                if p.promotion_id == promotion_id:
                    print("Promotion ID already exists!")
                    break
            else:
                name = input("Enter Promotion Name: ")
                try:
                    discount_rate = float(input("Enter Discount Rate (%): "))

                    if not 0 < discount_rate <= 100:
                        print("Discount must be between 1% and 100%!")
                        continue

                    start_date = input("Enter start date(YYYY-MM-DD): ")
                    end_date = input("Enter end date(YYYY-MM-DD): ")
                    
                    promotion = Promotion(
                        promotion_id,
                        name,
                        discount_rate,
                        start_date,
                        end_date
                    )
                except ValueError as e:
                    print("Cannot create promotion:", e)
                    continue

                promotions.append(promotion)
                Promotion.save_promotion(promotions)
        elif choice == "2":
            if not promotions:
                print("No promotions available.")
            else:
                for p in promotions:
                    status = "Active" if p.active() else "Inactive"
                    print(f"\nID: {p.promotion_id}")
                    print(f"Name: {p.name}")
                    print(f"Discount: {p.discount_rate}%")
                    print(f"Period: {p.start_date} to {p.end_date}")
                    print(f"Status: {status}")

        elif choice == "3":
            break

        else:
            print("Invalid choice!")

def view_promotions(promotions):
    print("\n========== Available Promotions ==========")
    active_promotion = Promotion.get_active_promotion(promotions)

    if active_promotion:
        print(f"Promotion Name : {active_promotion.name}")
        print(f"Discount       : {active_promotion.discount_rate}%")
        print(f"Start Date     : {active_promotion.start_date}")
        print(f"End Date       : {active_promotion.end_date}")
    else:
        print("There are no active promotions right now.")

    print("=" * 45)

def customer_dashboard(customer, promotions):

    cart = Cart(customer, products, shopping_carts)

    while True:
        print("\n ======== Customer Dashboard ==========")
        print("1. View Products")
        print("2. Search Products")
        print("3. Filter Products")
        print("4. View Shopping Cart")
        print("5. Place Order")
        print("6. My Orders")
        print("7. Cancel Order")
        print("8. View my profile")
        print("9. Update my profile")
        print("10. logout")

        choice = input("Choose an option: ")

        if choice == "1":
            print("\n =========== Promotion ===========")
            active_promotion = Promotion.get_active_promotion(promotions)
            if active_promotion:
                print(f"{active_promotion.name} - {active_promotion.discount_rate}% OFF")
                print(f"Promotion Period: {active_promotion.start_date} to {active_promotion.end_date}")
            else:
                print("No active promotion.")
            print()
            print("\n ========== Product List ==========")
            print(f"{'ID':<5}{'Product':<22}{'Price':<10}{'Stock':<10}{'Category'}")
            print("-" * 65)

            for product in products:
                product.display_info()

            print("-"*65)
            print("Total product:", len(products))
            
        elif choice == "2":
            Product.search_products(products)
        elif choice == "3":
            Product.filter_products(products)
        elif choice == "4":
            while True:
                print("\n ========= Shopping Cart Menu =========")
                print("1. Add product to cart")
                print("2. View shopping cart")
                print("3. Remove product from cart")
                print("4. Back to dashboard")

                cart_choice = input("Choose an option: ")

                if cart_choice == "1":
                    cart.add_to_cart()
                elif cart_choice == "2":
                    cart.view_cart()
                elif cart_choice == "3":
                    cart.remove_from_cart()
                elif cart_choice == "4":
                    break
                else:
                    print("Invalid choice!")
        elif choice == "5":
            Order.place_order(customer, products, shopping_carts, orders, promotions)
        elif choice == "6":
            Order.view_orders(customer, orders)
        elif choice == "7":
            Order.cancel_order(customer, products, orders)
        elif choice == "8":
            customer.view_profile()
        elif choice == "9":
            name = input("New name:")
            email = input("New email: ")
            email_exists = False 
            for c in customers:
                if c.email == email and c != customer:
                    email_exists = True
                    break
            if email_exists:
                print("Email already exists!")
            else:
                try:
                    old_email = customer.email
                    customer.update_profile(name, email)

                    if old_email != customer.email:
                        if old_email in shopping_carts:
                            shopping_carts[customer.email] = shopping_carts.pop(old_email)
                            Cart.save_cart(shopping_carts)

                        for order in orders:
                            if order.customer_email == old_email:
                                order.customer_email = customer.email

                        Order.save_orders(orders)
                        
                    Customer.save_customers(shopping_carts)

                except ValueError as e:
                    print("Profile update failed: ", e)

        elif choice == "10":
            print("Logged out successfully!")
            break
        else:
            print("Invalid choice!")

def admin_dashboard():

    while True:
        print("\n ======== Admin Dashboard ==========")
        print("1. Add New Products")
        print("2. View Products")
        print("3. Update Products")
        print("4. Delete Products")
        print("5. Inventory Management")
        print("6. View Orders")
        print("7. Promotion Management")
        print("8. Logout")

        choice = input("Choose an option: ")

        if choice == "1":
            Product.add_product(products)
            
        elif choice == "2":
            print("\n =========== Product List ===========")
            print(f"{'ID':<5}{'Product':<22}{'Price':<10}{'Stock':<10}{'Category'}")
            print("-" * 65)

            for product in products:
                product.display_info()

            print("-"*65)
            print("Total product:", len(products))
            
        elif choice == "3":
            Product.update_product(products)
        elif choice == "4":
            Product.delete_product(products)
        elif choice == "5":
            inventory_menu(products)
        elif choice == "6":
            Order.view_all_orders(orders)
        elif choice == "7":
            promotion_menu(promotions)
        elif choice == "8":
            print("Admin logged out!")
            break
        else:
            print("Invalid choice!")

def admin_login():
    print("\n ======= Admin Login =======")

    username = input("Enter username: ")
    password = input("Enter password: ")

    if admin.login(username, password):
        print("Admin login successfully!")
        admin_dashboard()
    else:
        print("Invalid username or password!")

def main():

    while True:
        print("\n ======   E-COMMERCE SYSTEM ======")
        print("1. Customer Register")
        print("2. Customer Login")
        print("3. Admin Login")
        print("4. Exit")

        choice = input("Chooes an option: ")
        if choice == "1":
            register_customer()
        elif choice == "2":
            customer = login_customer()

            if customer is not None:
                customer_dashboard(customer, promotions)
        elif choice == "3":
            admin_login()
        elif choice == "4":
            print("Thank you for using our system!")
            break

if __name__ == "__main__":
    main()
