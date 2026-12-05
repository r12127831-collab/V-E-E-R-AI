
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai

app = Flask(__name__)

CORS(app, resources={
    r"/chat": {
        "origins": [
            "https://r12127831-collab.github.io"
        ]
    }
})

api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

@app.route("/chat", methods=["POST"])
def chat():

    if not client:
        return jsonify({"error": "AI configuration missing"}), 500

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message is required"}), 400

    if len(message) > 4000:
        return jsonify({"error": "Message too long"}), 400

    if not isinstance(history, list):
        return jsonify({"error": "Invalid history"}), 400

    contents = []

    for item in history[-10:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        text = item.get("text", "")

        if role in ["user", "model"] and isinstance(text, str):
            contents.append({
                "role": role,
                "parts": [{"text": text[:4000]}]
            })

    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=contents,
            config={
                "system_instruction":
                "You are VEER AI, a helpful multilingual AI assistant. "
                "Answer clearly and politely. Support Gujarati, Hindi and English."
            }
        )

        return jsonify({"reply": response.text or "No response received."})

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({"error": "AI service temporarily unavailable"}), 500


@app.route("/")
def home():
    return "VEER AI Backend is Running!"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
  
