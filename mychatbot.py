# --- START OF FILE mychatbot.py ---

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from openai import OpenAI  # Corrected import for current library version
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# --- CHANGE 1: Updated OpenAI Client Initialization ---
# The OpenAI library (v1.0+) now requires you to instantiate a client.
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable not set!")
client = OpenAI(api_key=api_key)

# --- CHANGE 2: Removed Global Conversation History ---
# A global variable for conversation history is a major bug. It would be shared
# across ALL users, leading to data leaks and broken conversations.
# The chatbot is now stateless, responding to one message at a time.
# conversation_history = []  <- This has been removed.

@app.route('/')
def home():
    # Serves the main HTML page
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({"reply": "Please provide a valid message."}), 400
        
        # --- CHANGE 3: Updated API Call to OpenAI ---
        # The method is now client.chat.completions.create()
        # We send only the system prompt and the current user message.
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are Johnn AI, a helpful AI assistant. Be friendly, concise, and helpful."},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        ai_reply = response.choices[0].message.content.strip()
        
        # We no longer save the conversation to a shared global history.
        
        return jsonify({"reply": ai_reply})
    
    except Exception as e:
        print(f"Error processing chat request: {str(e)}")
        # Provide a more generic error to the user for security.
        return jsonify({"reply": "Sorry, I encountered an error processing your request. Please try again."}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000) # Removed debug=True for production, can be enabled for development.