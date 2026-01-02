from flask import Flask, render_template, request, jsonify
import requests
import time

app = Flask(__name__)

# --- CONFIGURATION ---
# Paste your Gemini API key here securely on the server side
API_KEY = "Paste_Your_API_Key_Here" 
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={API_KEY}"

def get_gemini_response(user_input):
    """
    Server-side function to communicate with Gemini API.
    Implements exponential backoff for reliability.
    """
    payload = {
        "contents": [{"parts": [{"text": user_input}]}],
        "systemInstruction": {
            "parts": [{"text": "You are Nova, a professional and helpful customer support bot. Keep answers concise and friendly."}]
        }
    }
    
    retries = 5
    delay = 1  # starting delay in seconds
    
    for i in range(retries):
        try:
            response = requests.post(GEMINI_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            
            # If rate limited or server error, wait and retry
            if response.status_code in [429, 500, 502, 503, 504]:
                time.sleep(delay)
                delay *= 2
                continue
            
            return f"Error: Received status code {response.status_code} from API."
            
        except Exception as e:
            if i == retries - 1:
                return f"Connection Error: {str(e)}"
            time.sleep(delay)
            delay *= 2
            
    return "The support server is currently overwhelmed. Please try again in a moment."

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    """
    Endpoint for the frontend to send messages to.
    """
    data = request.get_json()
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
        
    bot_reply = get_gemini_response(user_message)
    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(debug=True)