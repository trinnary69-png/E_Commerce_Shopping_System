from flask import Flask, render_template, request, redirect, url_for, session, flash
from product import Product
from customer import Customer
from cart import Cart
from order import Order
from promotion import Promotion
from payment import Payment
from admin import Admin
admin = Admin("admin", "12345")

app = Flask(__name__)
app.secret_key = "ecommerce_secret_key"

products = Product.load_products()
shopping_carts = Cart.load_cart(products)
customers = Customer.load_customers()
orders = Order.load_orders(products)
promotions = Promotion.load_promotions()

@app.route("/")
def home():
    return render_template("index.html", products=products)

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == admin.username and password == admin.password:

            session["admin"] = username

            flash("Admin login successfully!")

            return redirect(url_for("admin_login"))

        else:
            flash("Invalid username or password!")

    return render_template(
        "admin.html",
        products=products,
        orders=orders
    )

@app.route("/admin/orders")
def admin_orders():

    if "admin" not in session:
        flash("Please login as admin first!")
        return redirect(url_for("admin_login"))

    return render_template(
        "admin.html",
        products=products,
        orders=orders
    )

@app.route("/admin/add_product", methods=["POST"])
def add_product():

    if "admin" not in session:
        flash("Please login as admin first!")
        return redirect(url_for("admin_login"))

    product_id = request.form["product_id"].strip()

    # Check duplicate product ID
    for product in products:
        if product.product_id == product_id:
            flash("Product ID already exists!")
            return redirect(url_for("admin_login"))

    name = request.form["name"]
    price = float(request.form["price"])
    quantity = int(request.form["quantity"])
    category = request.form["category"]
    image = request.form["image"]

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

    flash("Product added successfully!")

    return redirect(url_for("admin_login"))

@app.route("/admin/edit_product/<product_id>", methods=["POST"])
def edit_product(product_id):

    if "admin" not in session:
        flash("Please login as admin first!")
        return redirect(url_for("admin_login"))

    for product in products:

        if product.product_id == product_id:

            product.name = request.form["name"]
            product.price = float(request.form["price"])
            product.quantity = int(request.form["quantity"])
            product.category = request.form["category"]
            product.image = request.form["image"]

            Product.save_products(products)

            flash("Product updated successfully!")

            return redirect(url_for("admin_login"))

    flash("Product not found!")

    return redirect(url_for("admin_login"))
@app.route("/admin/delete_product/<product_id>", methods=["POST"])
def delete_product(product_id):

    if "admin" not in session:
        flash("Please login as admin first!")
        return redirect(url_for("admin_login"))

    for product in products:

        if product.product_id == product_id:

            products.remove(product)

            Product.save_products(products)

            flash("Product deleted successfully!")

            return redirect(url_for("admin_login"))

    flash("Product not found!")

    return redirect(url_for("admin_login"))

@app.route("/admin/logout")
def admin_logout():

    session.pop("admin", None)

    flash("Admin logged out successfully!")

    return redirect(url_for("admin_login"))

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        # Check if email already exists
        for customer in customers:
            if customer.email == email:
                flash("Email already registered!")
                return redirect(url_for("register"))

        # Create new customer
        customer_id = len(customers) + 1

        new_customer = Customer(
            customer_id,
            name,
            email,
            password
        )

        customers.append(new_customer)

        # Save customer information to CSV
        Customer.save_customers(customers)

        flash("Registration successful! Please login.")

        return redirect(url_for("home"))

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        for customer in customers:
            if customer.email == email and customer.password == password:

                session["customer_email"] = customer.email

                flash("Login successful!")

                return redirect(url_for("home"))

        flash("Invalid email or password!")
        return redirect(url_for("login"))

    return render_template("login.html")
@app.route("/logout")
def logout():

    session.pop("customer_email", None)

    flash("You have logged out successfully!")

    return redirect(url_for("home"))
@app.route("/cart")
def view_cart():

    if "customer_email" not in session:
        flash("Please login first!")
        return redirect(url_for("login"))

    email = session["customer_email"]

    cart = shopping_carts.get(email, [])

    total = 0

    for item in cart:
        product = item["product"]
        quantity = item["quantity"]

        total += product.price * quantity

    return render_template(
        "cart.html",
        cart=cart,
        total=total
    )
@app.route("/update_cart/<product_id>", methods=["POST"])
def update_cart(product_id):

    if "customer_email" not in session:
        return redirect(url_for("login"))

    email = session["customer_email"]
    cart = shopping_carts.get(email, [])

    try:
        quantity = int(request.form["quantity"])
    except ValueError:
        flash("Please enter a valid quantity!")
        return redirect(url_for("view_cart"))

    product = next(
        (p for p in products if p.product_id == product_id),
        None
    )

    if product is None:
        flash("Product not found!")
        return redirect(url_for("view_cart"))

    if quantity <= 0:
        flash("Quantity must be greater than zero!")
        return redirect(url_for("view_cart"))

    if quantity > product.quantity:
        flash("Not enough stock!")
        return redirect(url_for("view_cart"))

    for item in cart:
        if item["product"].product_id == product_id:
            item["quantity"] = quantity
            Cart.save_cart(shopping_carts)
            flash("Cart updated successfully!")
            break

    return redirect(url_for("view_cart"))

@app.route("/add_to_cart/<product_id>", methods=["POST"])
def add_to_cart(product_id):

    if "customer_email" not in session:
        flash("Please login first!")
        return redirect(url_for("home"))

    email = session["customer_email"]

    product = next(
        (p for p in products if p.product_id == product_id),
        None
    )

    if product is None:
        flash("Product not found!")
        return redirect(url_for("home"))

    try:
        quantity = int(request.form.get("quantity", 1))
    except ValueError:
        flash("Invalid quantity!")
        return redirect(url_for("home"))

    if quantity <= 0:
        flash("Quantity must be greater than zero!")
        return redirect(url_for("home"))

    cart = shopping_carts.setdefault(email, [])

    for item in cart:
        if item["product"].product_id == product_id:

            if item["quantity"] + quantity > product.quantity:
                flash("Not enough stock!")
                return redirect(url_for("home"))

            item["quantity"] += quantity
            Cart.save_cart(shopping_carts)
            flash("Cart updated successfully!")
            return redirect(url_for("home"))

    if quantity > product.quantity:
        flash("Not enough stock!")
        return redirect(url_for("home"))

    cart.append({
        "product": product,
        "quantity": quantity
    })

    Cart.save_cart(shopping_carts)

    flash("Product added to cart!")

    return redirect(url_for("home"))

@app.route("/remove_from_cart/<product_id>", methods=["POST"])
def remove_from_cart(product_id):

    if "customer_email" not in session:
        return redirect(url_for("login"))

    email = session["customer_email"]
    cart = shopping_carts.get(email, [])

    for item in cart:
        if item["product"].product_id == product_id:
            cart.remove(item)
            Cart.save_cart(shopping_carts)
            flash("Product removed successfully!")
            break

    return redirect(url_for("view_cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "customer_email" not in session:
        flash("Please login first!")
        return redirect(url_for("login"))

    email = session["customer_email"]
    cart = shopping_carts.get(email, [])

    if not cart:
        flash("Your shopping cart is empty!")
        return redirect(url_for("view_cart"))

    # Calculate subtotal
    subtotal = 0

    for item in cart:
        product = item["product"]
        quantity = item["quantity"]
        subtotal += product.price * quantity

    # Check active promotion
    active_promotion = Promotion.get_active_promotion(promotions)

    if active_promotion:
        discount_rate = active_promotion.discount_rate
        promotion_name = active_promotion.name
    else:
        discount_rate = 0
        promotion_name = None

    # Calculate payment
    payment = Payment(subtotal, discount_rate)

    if request.method == "POST":

        # Check stock again before confirming
        for item in cart:
            product = item["product"]

            if item["quantity"] > product.quantity:
                flash(f"Not enough stock for {product.name}!")
                return redirect(url_for("view_cart"))

        # Create order
        order_id = len(orders) + 1

        order = Order(
            order_id,
            email,
            list(cart),
            subtotal,
            discount_rate
        )

        orders.append(order)

        # Reduce product inventory
        for item in cart:
            product = item["product"]
            product.quantity -= item["quantity"]

        # Save updated information
        Product.save_products(products)
        Order.save_orders(orders)

        shopping_carts[email] = []
        Cart.save_cart(shopping_carts)

        flash("Your order was placed successfully!")
        return redirect(url_for("home"))

    return render_template(
        "checkout.html",
        cart=cart,
        subtotal=subtotal,
        payment=payment,
        promotion_name=promotion_name
    )
@app.route("/my_orders")
def my_orders():

    if "customer_email" not in session:
        flash("Please login first!")
        return redirect(url_for("login"))

    email = session["customer_email"]

    customer_orders = [
        order for order in orders
        if order.customer_email == email
    ]

    return render_template(
        "my_orders.html",
        orders=customer_orders
    )

if __name__ == "__main__":
    app.run(debug=True)