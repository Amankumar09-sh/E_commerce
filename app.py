import streamlit as st
import database as db
import os

# Initialize database
db.init_db()

# Page config
st.set_page_config(page_title="E-Mangal Bajar", page_icon="Screenshot 2026-04-18 140538.png", layout="wide")

# Load CSS
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

if os.path.exists("styles.css"):
    local_css("styles.css")

# --- SIDEBAR NAVIGATION ---
st.sidebar.image("Screenshot 2026-04-18 140538.png", use_container_width=True)
st.sidebar.title("E-Mangal Bajar")
st.sidebar.markdown("Welcome to your one-stop shop!")
page = st.sidebar.radio("Navigate", ["Storefront", "Shopping Cart", "My Orders", "Admin Dashboard"])

# --- STOREFRONT PAGE ---
if page == "Storefront":
    st.title("🛍️ Latest Products")
    st.markdown("Discover the best deals on top-quality products.")
    
    products = db.get_products()
    
    if not products:
        st.info("No products available currently.")
    else:
        # Create a grid layout
        cols = st.columns(3)
        for index, row in enumerate(products):
            col = cols[index % 3]
            with col:
                # Custom HTML for product card
                st.markdown(f"""
                <div class="product-card">
                    <img src="{row['image_url']}" class="product-image">
                    <div class="product-title">{row['name']}</div>
                    <div class="product-category">{row['category']}</div>
                    <div class="product-price">₹{row['price']:,.2f}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Add to cart button
                if st.button("Add to Cart", key=f"add_{row['id']}", type="primary"):
                    db.add_to_cart(row['id'])
                    st.toast(f"Added {row['name']} to cart!")
        
        st.markdown("<br><br>", unsafe_allow_html=True)

# --- SHOPPING CART PAGE ---
elif page == "Shopping Cart":
    st.title("🛒 Your Shopping Cart")
    
    cart_items = db.get_cart_items()
    
    if not cart_items:
        st.info("Your cart is empty. Go to the Storefront to add items!")
    else:
        total_amount = 0
        for index, row in enumerate(cart_items):
            item_total = row['price'] * row['quantity']
            total_amount += item_total
            
            st.markdown(f"""
            <div class="cart-item">
                <div style="display: flex; align-items: center; gap: 15px;">
                    <img src="{row['image_url']}" style="width: 60px; height: 60px; border-radius: 8px; object-fit: cover;">
                    <div>
                        <div style="font-weight: 600;">{row['name']}</div>
                        <div style="color: #6b7280; font-size: 0.9rem;">₹{row['price']:,.2f} x {row['quantity']}</div>
                    </div>
                </div>
                <div style="font-weight: 700; font-size: 1.1rem;">₹{item_total:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns([8, 1])
            with col2:
                if st.button("❌", key=f"remove_{row['cart_id']}", help="Remove item"):
                    db.remove_from_cart(row['cart_id'])
                    st.rerun()

        st.markdown(f'<div class="cart-total">Total: ₹{total_amount:,.2f}</div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("💳 Proceed to Checkout", type="primary", use_container_width=True):
                db.checkout(total_amount)
                st.success("Order placed successfully!")
                st.balloons()
                st.rerun()

# --- MY ORDERS PAGE ---
elif page == "My Orders":
    st.title("📦 Order History")
    
    orders = db.get_orders()
    
    if not orders:
        st.info("You haven't placed any orders yet.")
    else:
        # Streamlit's st.dataframe can directly display a list of dicts
        st.dataframe(orders, use_container_width=True)

# --- ADMIN DASHBOARD ---
elif page == "Admin Dashboard":
    st.title("⚙️ Admin Dashboard")
    st.markdown("Manage products and view overall sales.")
    
    tab1, tab2 = st.tabs(["Add Product", "All Orders"])
    
    with tab1:
        st.subheader("Add New Product")
        with st.form("add_product_form"):
            name = st.text_input("Product Name")
            category = st.selectbox("Category", ["Electronics", "Fashion", "Groceries", "Books", "Accessories"])
            price = st.number_input("Price (₹)", min_value=1.0, value=100.0, step=10.0)
            image_url = st.text_input("Image URL", "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80")
            description = st.text_area("Description")
            
            submitted = st.form_submit_button("Add Product")
            if submitted:
                if name and image_url:
                    db.add_product(name, category, price, image_url, description)
                    st.success(f"Product '{name}' added successfully!")
                else:
                    st.error("Name and Image URL are required.")

    with tab2:
        st.subheader("All System Orders")
        orders = db.get_orders()
        if not orders:
            st.info("No orders in the system.")
        else:
            total_sales = sum(order['total_amount'] for order in orders)
            st.metric("Total Sales Revenue", f"₹{total_sales:,.2f}")
            st.dataframe(orders, use_container_width=True)
