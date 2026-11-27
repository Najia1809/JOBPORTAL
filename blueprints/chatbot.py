# blueprints/chatbot.py - the chat window sends the message here and gets the answer as json
from flask import Blueprint, request, jsonify
from assistant import answer

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/chatbot", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:300]   # server side check: not empty, max 300 letters
    if not message:
        return jsonify({"reply": "Please type a message.", "jobs": [], "link": None, "suggestions": []}), 400
    return jsonify(answer(message))
