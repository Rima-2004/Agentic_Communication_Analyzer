
import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from crew_setup import run_miscommunication

load_dotenv()
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/miscommunication", methods=["POST"])
def api_miscommunication():
    try:
        data = request.get_json() or {}
        text = (data.get("text") or "").strip()
        if not text:
            return jsonify({"error": "Please enter a message."}), 400

        result = run_miscommunication(text)  # now a dict
        # Preserve old shape while exposing rich data
        return jsonify({
            "result": result.get("result",""),
            "sentiment": result.get("sentiment", {}),
            "sections": result.get("sections", {})
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
