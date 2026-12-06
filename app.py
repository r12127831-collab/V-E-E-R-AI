
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai

app = Flask(__name__)

# CORS configuration
CORS(
    app,
    resources={
        r"/chat": {
            "origins": ["https://r12127831-collab.github.io"],
            "methods": ["POST", "OPTIONS"],
            "allow_headers": ["Content-Type"]
        }
    }
)

# Gemini API
api_key = os.environ.get("GEMINI_API_KEY")
@app.route("/health")
def health():
    key = os.environ.get("GEMINI_API_KEY", "")
    return jsonify({
        "backend": "VEER AI",
        "api_key_configured": bool(key.strip())
    })
client = genai.Client(api_key=api_key) if api_key else None


@app.route("/")
def home():
    return "VEER AI Backend is Running!"


@app.route("/chat", methods=["POST"])
def chat():

    if client is None:
        return jsonify({
            "error": "GEMINI_API_KEY is missing"
        }), 500

    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message is required"}), 400

    message = message.strip()

    if len(message) > 4000:
        return jsonify({"error": "Message too long"}), 400

    history = data.get("history", [])

    if not isinstance(history, list):
        return jsonify({"error": "Invalid history"}), 400

    contents = []

    for item in history[-10:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        text = item.get("text", "")

        if role in ["user", "model"] and isinstance(text, str):
            if text.strip():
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
                "Answer in Gujarati, Hindi or English according "
                "to the user's language."
            }
        )

        answer = response.text

        if not answer:
            answer = "Please try asking again."

        return jsonify({"reply": answer})

    except Exception:
        app.logger.exception("Gemini API Error")

        return jsonify({
            "error": "Gemini service failed. Check Render logs."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
