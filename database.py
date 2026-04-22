import sqlite3

DB_NAME = 'emangal.db'

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = dict_factory
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Create Products Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            image_url TEXT NOT NULL,
            description TEXT
        )
    ''')

    # Create Cart Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    # Create Orders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_amount REAL NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Check if products exist, otherwise add dummy data
    cursor.execute('SELECT COUNT(*) as count FROM products')
    res = cursor.fetchone()
    if res and res['count'] == 0:
        dummy_products = [
            ("Wireless Headphones", "Electronics", 2999.00, "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80", "High quality wireless headphones with noise cancellation."),
            ("Smart Watch", "Electronics", 1999.00, "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&q=80", "Track your fitness and receive notifications on the go."),
            ("Running Shoes", "Fashion", 1499.00, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&q=80", "Comfortable and light shoes for everyday running."),
            ("Laptop Backpack", "Accessories", 899.00, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&q=80", "Durable backpack with laptop compartment."),
            ("Gaming Mouse", "Electronics", 1299.00, "https://images.unsplash.com/photo-1527814050087-379381547994?w=500&q=80", "RGB gaming mouse with high precision sensor."),
            ("Sunglasses", "Fashion", 599.00, "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=500&q=80", "Stylish aviator sunglasses for summer.")
        ]
        cursor.executemany('''
            INSERT INTO products (name, category, price, image_url, description)
            VALUES (?, ?, ?, ?, ?)
        ''', dummy_products)

    conn.commit()
    conn.close()

def get_products():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    rows = cursor.fetchall()
    conn.close()
    return rows

def add_product(name, category, price, image_url, description):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO products (name, category, price, image_url, description)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, category, price, image_url, description))
    conn.commit()
    conn.close()

def add_to_cart(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, quantity FROM cart WHERE product_id = ?', (product_id,))
    item = cursor.fetchone()
    
    if item:
        cursor.execute('UPDATE cart SET quantity = quantity + 1 WHERE id = ?', (item['id'],))
    else:
        cursor.execute('INSERT INTO cart (product_id, quantity) VALUES (?, 1)', (product_id,))
    
    conn.commit()
    conn.close()

def get_cart_items():
    conn = get_connection()
    cursor = conn.cursor()
    query = '''
    SELECT c.id as cart_id, p.id as product_id, p.name, p.price, p.image_url, c.quantity
    FROM cart c
    JOIN products p ON c.product_id = p.id
    '''
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return rows

def remove_from_cart(cart_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM cart WHERE id = ?', (cart_id,))
    conn.commit()
    conn.close()

def checkout(total_amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO orders (total_amount) VALUES (?)', (total_amount,))
    cursor.execute('DELETE FROM cart')
    conn.commit()
    conn.close()

def get_orders():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY order_date DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows
