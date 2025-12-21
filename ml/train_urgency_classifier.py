import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

# Load data
data = pd.read_csv("data/training/urgency_train.csv")

X = data["text"]
y = data["urgency"]

# Build pipeline
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        stop_words="english",
        max_features=5000
    )),
    ("clf", LogisticRegression(max_iter=1000))
])

# Train
pipeline.fit(X, y)

# Evaluate
y_pred = pipeline.predict(X)
print("Urgency Classifier Report:")
print(classification_report(y, y_pred))

# Save model
joblib.dump(pipeline, "models/urgency_classifier.pkl")
print("Urgency classifier saved.")
