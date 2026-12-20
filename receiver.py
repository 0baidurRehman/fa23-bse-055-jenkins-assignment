import json
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Report receiver is running"

@app.route("/report", methods=["POST"])
def receive_report():
    report = request.get_json()

    with open("test-report.json", "w") as f:
        json.dump(report, f, indent=2)

    print("Test report received successfully")
    return jsonify({"message": "Report saved"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)