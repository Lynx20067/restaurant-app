from flask import Flask, render_template, request, redirect, session
import json
import random

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- Helper ----------
def load_products():
    with open("products.json") as f:
        return json.load(f)

def save_orders(data):
    with open("orders.json", "w") as f:
        json.dump(data, f)

def load_orders():
    with open("orders.json") as f:
        return json.load(f)

# ---------- Home ----------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    products = load_products()
    return render_template("menu.html", products=products)

# ---------- Signup ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        data = request.form

        otp = random.randint(1000, 9999)
        print("OTP:", otp)  # simulate OTP

        user = f"{data['email']},{data['phone']},{data['password']}\n"

        with open("users.txt", "a") as f:
            f.write(user)

        return redirect("/login")

    return render_template("signup.html")

# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with open("users.txt") as f:
            for line in f:
                email, phone, pwd = line.strip().split(",")
                if (username == email or username == phone) and password == pwd:
                    session["user"] = username
                    return redirect("/")

        return "Invalid Login"

    return render_template("login.html")

# ---------- Order ----------
@app.route("/order", methods=["POST"])
def order():
    items = request.form
    cart = []
    total = 0
    products = load_products()

    for i in products:
        qty = int(items.get(str(i["id"]), 0))
        if qty > 0:
            price = qty * i["price"]
            total += price
            cart.append({"name": i["name"], "qty": qty, "price": price})

    session["cart"] = cart
    session["total"] = total

    return render_template("bill.html", cart=cart, total=total)

# ---------- Confirm ----------
@app.route("/confirm")
def confirm():
    orders = load_orders()

    new_order = {
        "user": session["user"],
        "items": session["cart"],
        "status": "Pending"
    }

    orders.append(new_order)
    save_orders(orders)

    return redirect("/orders")

# ---------- View Orders ----------
@app.route("/orders")
def orders():
    all_orders = load_orders()
    user_orders = [o for o in all_orders if o["user"] == session["user"]]
    return render_template("orders.html", orders=user_orders)

# ---------- Admin ----------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    products = load_products()
    
    if request.method == "POST":
        name = request.form["name"]
        price = int(request.form["price"])
        stock = int(request.form.get("stock", 0))
        image = request.form["image"]

        products.append({
            "id": len(products)+1,
            "name": name,
            "price": price,
            "stock": stock,
            "image": "static/images/"+image
        })

        with open("products.json", "w") as f:
            json.dump(products, f)

    orders = load_orders()
    return render_template("admin.html", products=products, orders=orders)
#delete Product 
@app.route("/delete_product/<int:id>")
def delete_product(id):
    products = load_products()
    products = [p for p in products if p["id"] != id]

    # Reassign IDs after deletion
    for index, p in enumerate(products):
        p["id"] = index + 1

    with open("products.json", "w") as f:
        json.dump(products, f)

    return redirect("/admin")
# ---------- Update Order ----------
@app.route("/deliver/<int:id>")
def deliver(id):
    orders = load_orders()
    orders[id]["status"] = "Delivered"
    save_orders(orders)
    return redirect("/admin")
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")
if __name__ == "__main__":
    app.run()