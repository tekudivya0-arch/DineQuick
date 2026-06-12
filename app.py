from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = 'dine_quick_hackathon_system_key'

USER_DB = {"admin": "password123"}

# Changed to a globally mutable list so you can append new items dynamically
MENU_ITEMS = [
    {"id": 1, "name": "Paneer Tikka Angara", "category": "Starters", "price": 280, "description": "Spicy clay-oven roasted cottage cheese blocks.", "type": "veg"},
    {"id": 2, "name": "Crispy Veg Salt & Pepper", "category": "Starters", "price": 220, "description": "Batter-fried exotic veggies tossed in pepper crunch.", "type": "veg"},
    {"id": 3, "name": "Chicken Seekh Kebab", "category": "Starters", "price": 340, "description": "Minced chicken skewers spiced with fresh mint.", "type": "non-veg"},
    {"id": 4, "name": "Kadhai Paneer Special", "category": "Mains", "price": 360, "description": "Paneer cubes cooked with bell peppers in thick gravy.", "type": "veg"},
    {"id": 5, "name": "Dal Makhani Grand", "category": "Mains", "price": 290, "description": "Slow-cooked black lentils simmered overnight with butter.", "type": "veg"},
    {"id": 6, "name": "Murgh Butter Masala", "category": "Mains", "price": 420, "description": "Tandoori chicken shredded and cooked in butter sauce.", "type": "non-veg"},
    {"id": 7, "name": "Premium Butter Naan", "category": "Mains", "price": 60, "description": "Flaky tandoori flatbread brushed with pure butter.", "type": "veg"},
    {"id": 8, "name": "Fresh Lime Soda", "category": "Beverages", "price": 90, "description": "Refreshing lime mix served sweet or salted.", "type": "veg"}
]

ORDERS = [
    {"id": 1041, "table": "2", "order_details": "1 x Paneer Tikka Angara, 2 x Premium Butter Naan", "status": "New", "time": "2 min ago"}
]

ACTIVE_TABLES = {"T1": "Checked", "T2": "Checked", "T3": "Ordering", "T4": "Checked"}

@app.route('/')
def index():
    return redirect(url_for('register'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username and password:
            USER_DB[username] = password
            flash('Registration successful! Please login below.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username in USER_DB and USER_DB[username] == password:
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials, try again.')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    # Dynamically separate items for clean layout rendering
    starters = [i for i in MENU_ITEMS if i['category'] == 'Starters']
    mains = [i for i in MENU_ITEMS if i['category'] == 'Mains']
    beverages = [i for i in MENU_ITEMS if i['category'] == 'Beverages']
    return render_template('dashboard.html', starters=starters, mains=mains, beverages=beverages, orders=ORDERS, menu=MENU_ITEMS, tables=ACTIVE_TABLES)

# --- ROUTE 1: PLACES THE DYNAMIC LIVE CART ORDERS ---
@app.route('/api/place_order', methods=['POST'])
def place_order():
    data = request.json
    order_id = len(ORDERS) + 1042
    
    new_order = {
        "id": order_id,
        "table": data.get('table', '4'),
        "order_details": data.get('summary', ''),
        "status": "New",
        "time": "Just Now"
    }
    ORDERS.insert(0, new_order)
    return jsonify({"success": True, "order_id": order_id})

# --- ROUTE 2: ADDS NEW ITEMS DYNAMICALLY FROM ADMIN PANEL ---
@app.route('/admin/add_item', methods=['POST'])
def add_menu_item():
    name = request.form.get('name')
    category = request.form.get('category')
    price = int(request.form.get('price', 0))
    description = request.form.get('description')
    item_type = request.form.get('type') # 'veg' or 'non-veg'
    
    if name and category and price:
        new_id = len(MENU_ITEMS) + 1
        MENU_ITEMS.append({
            "id": new_id,
            "name": name,
            "category": category,
            "price": price,
            "description": description,
            "type": item_type
        })
        flash('New food item added successfully to the menu card!', 'success')
    
    return redirect(url_for('dashboard'))

@app.route('/status/<int:order_id>/<string:next_step>')
def change_status(order_id, next_step):
    for order in ORDERS:
        if order['id'] == order_id:
            order['status'] = next_step
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)