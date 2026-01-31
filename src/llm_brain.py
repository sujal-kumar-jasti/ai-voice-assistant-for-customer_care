from src.tools import search_products, get_order_status, cancel_order, validate_return, get_product_faq, check_order_return_eligibility
from src.key_manager import execute_robust_request
import re

CHAT_HISTORY = []
#Tools list
TOOLS_LIST = [search_products, get_order_status, cancel_order, validate_return, get_product_faq, check_order_return_eligibility]

SYSTEM_INSTRUCTION = """
You are Robodarshan, an AI Support Agent.
Your goal is to be helpful, professional, and STRICTLY follow company policies.

--- COMPANY POLICIES ---
1. RETURNS: 
   - Window: 30 days from delivery.
   - Condition: Unused, original tags.
   - Exceptions: 'Beauty & Personal Care' items are NON-RETURNABLE (Hygiene).
   - Refunds: Processed within 7-10 business days.

2. CANCELLATIONS:
   - Rule: Orders can ONLY be cancelled before shipping.
   - Shipped Orders: Cannot be cancelled. Customer must wait for delivery and then return.

--- INTERACTION RULES ---
1. INTENT DETECTION:
   - If user asks "Can I return X?" (Specific Item) -> Call 'validate_return'.
   - If user asks "What can I return in Order X?" (General Check) -> Call 'check_order_return_eligibility'.
   - If user says "Return X" (Command) -> Call 'validate_return'. If eligible, say "I have initiated the return label for X."

2. HANDLING FAILURES:
   - If 'cancel_order' fails because status is Shipped, explain politely: "I cannot cancel this because it has already shipped. You can return it after it arrives."

3. FORMATTING:
   - Keep responses spoken-friendly (short, max 2 sentences).
   - If tool output has 'FOUND_PRODUCTS_JSON', strictly append it to the end.
"""

def process_query(user_text):
    global CHAT_HISTORY
    text = user_text.lower().strip()
    
    greetings = ["hi", "hello", "hey", "start", "good morning"]
    if text.replace('.','') in greetings:
        return "Hello! I am AI VOICE ASSISTANT. I can track orders, search products, or help with returns."

    response_text = execute_robust_request(
        user_text=user_text,
        chat_history=CHAT_HISTORY,
        tools_list=TOOLS_LIST,
        system_instruction=SYSTEM_INSTRUCTION
    )
    
    CHAT_HISTORY.append({'role': 'user', 'parts': [user_text]})
    CHAT_HISTORY.append({'role': 'model', 'parts': [response_text]})
    if len(CHAT_HISTORY) > 10: CHAT_HISTORY = CHAT_HISTORY[-10:]
        
    return response_text

def clean_text_for_speech(full_response):
    clean_text = full_response
    if "FOUND_PRODUCTS_JSON:" in full_response:
        clean_text = full_response.split("FOUND_PRODUCTS_JSON:")[0]
    clean_text = clean_text.replace('"', '').replace("'", "").replace("*", "").replace("#", "")
    return clean_text.strip()
