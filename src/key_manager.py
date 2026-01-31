import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# --- 1. CONFIGURATION POOL (Dynamic & Unlimited) ---
API_KEYS = []

# A. Check for the Standard Key (Best for simple setup)
if os.getenv("GOOGLE_API_KEY"):
    API_KEYS.append(os.getenv("GOOGLE_API_KEY"))

# B. Check for Rotational Keys (GOOGLE_API_KEY_1, _2, _3...)
# Loop until we stop finding keys. This allows unlimited scaling.
i = 1
while True:
    key = os.getenv(f"GOOGLE_API_KEY_{i}")
    if not key:
        break 
    API_KEYS.append(key)
    i += 1

# Remove duplicates (in case someone put the same key in both places)
API_KEYS = list(set(API_KEYS))

if not API_KEYS:
    print("CRITICAL WARNING: No Google API Keys found. Please set GOOGLE_API_KEY in .env")

# --- 2. SPEED-FIRST MODEL LIST ---
MODELS = [
    "gemini-2.5-flash-lite-preview-09-2025", # Instant
    "gemini-2.5-flash-preview-09-2025",      # Balanced
    "gemini-3-flash-preview"                 # Smartest
]

STATE_FILE = "api_state.json"

def get_state():
    """Reads where we left off (e.g., Key 4, Model 1)."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                state = json.load(f)
                if state["key_idx"] < len(API_KEYS) and state["model_idx"] < len(MODELS):
                    return state
        except:
            pass
    return {"key_idx": 0, "model_idx": 0}

def save_state(key_idx, model_idx):
    """Remembers the working combination."""
    with open(STATE_FILE, "w") as f:
        json.dump({"key_idx": key_idx, "model_idx": model_idx}, f)

def rotate_connection(current_key_idx, current_model_idx):
    """Calculates the NEXT Key/Model combination."""
    next_model_idx = current_model_idx + 1
    next_key_idx = current_key_idx
    
    # If we ran out of models for this key, switch to NEXT KEY and reset model to 0
    if next_model_idx >= len(MODELS):
        next_model_idx = 0
        next_key_idx += 1
    
    # If we ran out of KEYS, loop back to KEY 0 (Circular)
    if next_key_idx >= len(API_KEYS):
        next_key_idx = 0
    
    return next_key_idx, next_model_idx

def execute_robust_request(user_text, chat_history, tools_list, system_instruction):
    if not API_KEYS:
        return "System Error: API Key missing. Please check server logs."

    state = get_state()
    key_idx = state["key_idx"]
    model_idx = state["model_idx"]
    
    # Safety check if keys list changed size between runs
    if key_idx >= len(API_KEYS): key_idx = 0
    
    attempts = 0
    # Stop if we tried every key/model combo
    max_attempts = len(API_KEYS) * len(MODELS)

    while attempts < max_attempts:
        current_key = API_KEYS[key_idx]
        current_model = MODELS[model_idx]
        
        try:
            genai.configure(api_key=current_key)
            model = genai.GenerativeModel(
                model_name=current_model,
                tools=tools_list,
                system_instruction=system_instruction
            )
            chat = model.start_chat(history=chat_history, enable_automatic_function_calling=True)
            response = chat.send_message(user_text)
            
            # Success! Save state and return
            save_state(key_idx, model_idx)
            return response.text
            
        except Exception as e:
            print(f"Error on Key {key_idx+1} | {current_model}: {e}")
            key_idx, model_idx = rotate_connection(key_idx, model_idx)
            attempts += 1
            
    return "System Overload. All API connections are currently busy. Please try again in 30 seconds."
