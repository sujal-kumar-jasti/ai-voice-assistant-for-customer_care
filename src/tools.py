import pandas as pd
from datetime import datetime
import json
import os
import re
import urllib.parse 

# 1.DATA LOADING
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

try:
    CATALOG = pd.read_json(os.path.join(DATA_DIR, 'product_catalog.json'))
    ORDERS = pd.read_json(os.path.join(DATA_DIR, 'order_database.json'))
    FAQS = pd.read_json(os.path.join(DATA_DIR, 'product_faqs.json'))
    ORDERS['order_date'] = pd.to_datetime(ORDERS['order_date'])
    print("All Data Loaded Successfully")
except Exception as e:
    print(f"CRITICAL ERROR: Data Loading Failed. {e}")
    CATALOG, ORDERS, FAQS = pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

#  HELPER: Smart ID Normalizer
def normalize_id(raw_input):
    text = str(raw_input).lower()
    word_map = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
                'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'zero': '0'}
    for word, digit in word_map.items():
        text = text.replace(word, digit)
    digits = re.sub(r'\D', '', text)
    if digits:
        return f"O{digits.zfill(4)}"
    return raw_input.upper()

# HELPER: Visual Card Generator
def format_product_card(products_df):
    cards = []
    for _, row in products_df.iterrows():
        safe_name = urllib.parse.quote(row['product_name'])
        cards.append({
            "name": row['product_name'],
            "price": row['price'],
            "rating": row['rating'],
            "stock": row['stock_available'],
            "image": f"https://placehold.co/300x200/2563eb/FFF?text={safe_name}"
        })
    return json.dumps(cards)

# TOOL 1: Search (Fixed for Plurals)
def search_products(query: str):
    if CATALOG.empty: return "System Error: Catalog not loaded."
    clean_query = query.lower().strip()
    if clean_query.endswith('s'):
        clean_query = clean_query[:-1]
        
    mask = CATALOG['product_name'].str.contains(clean_query, case=False, na=False) | \
           CATALOG['category'].str.contains(clean_query, case=False, na=False)
           
    results = CATALOG[mask].head(3)
    if results.empty: return "No products found matching that query."
    return f"FOUND_PRODUCTS_JSON:{format_product_card(results)}"

# TOOL 2: Order Tracking
def get_order_status(order_id: str):
    if ORDERS.empty: return "System Error: Orders not loaded."
    clean_id = normalize_id(order_id)
    order = ORDERS[ORDERS['order_id'] == clean_id]
    if order.empty: return f"Order {clean_id} not found."
    
    status = order.iloc[0]['order_status']
    items = ", ".join([p['product_name'] for p in order.iloc[0]['products']])
    return f"Order {clean_id} is **{status}**. Items: {items}."

# TOOL 3: Cancellation
def cancel_order(order_id: str):
    if ORDERS.empty: return "System Error: Orders not loaded."
    clean_id = normalize_id(order_id)
    order = ORDERS[ORDERS['order_id'] == clean_id]
    if order.empty: return "Order not found."
    
    status = order.iloc[0]['order_status']
    non_cancellable = ['Shipped', 'Out for Delivery', 'Delivered', 'Cancelled']
    
    if status in non_cancellable:
        return f"FAILED: Order {clean_id} is already '{status}'. Per policy, dispatched items cannot be cancelled."
    
    return f"SUCCESS: Order {clean_id} has been cancelled. Refund initiated (7-10 business days)."

# TOOL 4: Single Item Return Check
def validate_return(order_id: str, product_name: str):
    if ORDERS.empty: return "System Error: Orders not loaded."
    clean_id = normalize_id(order_id)
    order = ORDERS[ORDERS['order_id'] == clean_id]
    if order.empty: return "Order not found."
    
    prod_info = CATALOG[CATALOG['product_name'].str.contains(product_name, case=False, na=False)]
    if not prod_info.empty:
        category = prod_info.iloc[0]['category']
        if category == "Beauty & Personal Care":
            return f"INELIGIBLE: '{product_name}' is a Personal Care item. Returns are not allowed for hygiene reasons."
    order_date = order.iloc[0]['order_date']
    today = datetime(2026, 2, 1) 
    days_passed = (today - order_date).days
    
    if days_passed > 30:
        return f"INELIGIBLE: Order delivered {days_passed} days ago. Policy requires returns within 30 days."
        
    return f"ELIGIBLE: Yes, '{product_name}' meets all return criteria."

# TOOL 5: FAQ
def get_product_faq(product_name: str):
    if FAQS.empty: return "System Error."
    mask = FAQS['product_name'].str.contains(product_name, case=False, na=False)
    if not mask.any(): return "No specific FAQ found for this item."
    item = FAQS[mask].iloc[0]['faqs'][0]
    return f"Q: {item['question']} A: {item['answer']}"

# TOOL 6: Whole Order Return Check
def check_order_return_eligibility(order_id: str):
    if ORDERS.empty: return "System Error: Orders not loaded."
    clean_id = normalize_id(order_id)
    order = ORDERS[ORDERS['order_id'] == clean_id]
    if order.empty: return f"Order {clean_id} not found."
    
    products = order.iloc[0]['products']
    order_date = order.iloc[0]['order_date']
    today = datetime(2026, 2, 1) 
    days_passed = (today - order_date).days
    
    if days_passed > 30:
        return f"None of the items in Order {clean_id} are returnable because the 30-day return window has passed (delivered {days_passed} days ago)."

    report = []
    for item in products:
        p_name = item['product_name']
        is_hygiene_item = False
        prod_info = CATALOG[CATALOG['product_name'].str.contains(p_name, case=False, na=False)]
        
        if not prod_info.empty:
            if prod_info.iloc[0]['category'] == "Beauty & Personal Care":
                is_hygiene_item = True
        
        if is_hygiene_item:
            report.append(f"{p_name} (No - Personal Care)")
        else:
            report.append(f"{p_name} (Yes)")
            
    return f"Return Status for Order {clean_id}: " + ", ".join(report)
