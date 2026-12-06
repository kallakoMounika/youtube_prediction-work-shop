import pandas as pd
from flask import Flask, request, jsonify, send_file
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
FEATURES = ["Subscribers", "Total_Views", "Videos_Uploaded", "Avg_Views_Per_Video"]

# Load dataset and train the model
df = pd.read_csv("youtube_earnings.csv")
X = df[FEATURES]
y = df["Monthly_Earnings"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(X_train, y_train)
accuracy = round(model.score(X_test, y_test) * 100, 1)
print("Model trained successfully. Open http://127.0.0.1:5000")


@app.route("/")
def home():
    return send_file("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        values = [float(data[f]) for f in FEATURES]
        if any(v < 0 for v in values):
            return jsonify(error="Values cannot be negative."), 400
        result = float(model.predict(pd.DataFrame([values], columns=FEATURES))[0])
        return jsonify(prediction=round(max(result, 0), 2), accuracy=accuracy)
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Please fill in all fields with valid numbers."), 400


if __name__ == "__main__":
    app.run(debug=True)
