from flask import Flask, render_template, request, jsonify
from src.llm_brain import process_query, clean_text_for_speech
import json

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    data = request.json
    user_message = data.get('message')
    
    if not user_message:
        return jsonify({"error": "No message"}), 400
    
    # 1. Get Full AI Response (Text + JSON)
    full_response = process_query(user_message)
    
    # 2. Extract Visuals
    visual_payload = None
    if "FOUND_PRODUCTS_JSON:" in full_response:
        try:
            parts = full_response.split("FOUND_PRODUCTS_JSON:")
            json_str = parts[1].strip()
            # Clean potential markdown wrapping
            json_str = json_str.replace("```json", "").replace("```", "")
            visual_payload = json_str
        except:
            print("Visual Parsing Error")

    # 3. Clean Text for Voice
    speech_text = clean_text_for_speech(full_response)

    return jsonify({
        "response": speech_text, 
        "visuals": visual_payload
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
