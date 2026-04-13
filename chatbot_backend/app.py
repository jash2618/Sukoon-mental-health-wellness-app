
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import joblib

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# 🔹 Load Questions
with open("questions.json") as f:
    questions = json.load(f)

# 🔹 Load Recommendations
with open("recommendation.json") as f:
    recommendations = json.load(f)

# 🔹 Load Models
phq9_model = joblib.load("models/phq9_model (1).pkl")
gad7_model = joblib.load("models/gad7_model.pkl")
swls_model = joblib.load("models/swls_model.pkl")

answers = {}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get_node")
def get_node():
    node_id = request.args.get("node")
    value = request.args.get("value", type=int)

    if node_id in questions:
        node = questions[node_id]

        if value is not None:
            answers[node_id] = value

        if node_id.startswith("end"):
            result = calculate_predictions(answers)
            return jsonify({"id": "result", "text": result, "options": []})

        return jsonify(node)

    return jsonify({"id": "error", "text": "Node not found", "options": []})


def format_recommendation(label, category):
    """Format recommendation JSON into chatbot-friendly text"""
    rec = recommendations.get(category, {}).get(label, None)
    if not rec:
        return "No specific recommendation found."

    text = f"💡 {rec['message']}\n\n"

    if "tips" in rec:
        text += "👉 Suggested Tips:\n"
        for tip in rec["tips"]:
            text += f"   • {tip}\n"

    if "resources" in rec:
        text += "\n📌 Helpful Resources:\n"
        for res in rec["resources"]:
            text += f"   • {res['title']}: {res['link']}\n"

    return text.strip()


def calculate_predictions(answers):
    results = []

    # ---- PHQ-9 ----
    if any(k.startswith("phq") for k in answers.keys()):
        X = [answers.get(f"phq_q{i}", 0) for i in range(1, 10)]
        score = sum(X)
        label = phq9_model.predict([X])[0]
        rec_text = format_recommendation(label, "PHQ-9")
        results.append(f"✅ PHQ-9\n📊 Score: {score}\n🧠 Level: {label}\n\n{rec_text}")

    # ---- GAD-7 ----
    if any(k.startswith("gad") for k in answers.keys()):
        X = [answers.get(f"gad_q{i}", 0) for i in range(1, 8)]
        score = sum(X)
        label = gad7_model.predict([X])[0]
        rec_text = format_recommendation(label, "GAD-7")
        results.append(f"✅ GAD-7\n📊 Score: {score}\n🧠 Level: {label}\n\n{rec_text}")

    # ---- SWLS ----
    if any(k.startswith("swls") for k in answers.keys()):
        X = [answers.get(f"swls_q{i}", 0) for i in range(1, 6)]
        score = sum(X)
        label = swls_model.predict([X])[0]
        rec_text = format_recommendation(label, "SWLS")
        results.append(f"✅ SWLS\n📊 Score: {score}\n😊 Level: {label}\n\n{rec_text}")

    return "\n\n-------------------------\n\n".join(results) if results else "⚠️ No assessment done."


if __name__ == "__main__":
    app.run(debug=True, host='127.0.0.1', port=5001)

