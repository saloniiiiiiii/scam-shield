import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, classification_report
import joblib

# 1. Load the data (two columns: label and text, separated by a tab)
data = pd.read_csv("data/SMSSpamCollection", sep="\t", names=["label", "text"])

# 2. Convert labels to numbers: ham = 0, spam = 1
data["label"] = data["label"].map({"ham": 0, "spam": 1})

# 3. Split into training data (80%) and test data (20%)
X_train, X_test, y_train, y_test = train_test_split(
    data["text"], data["label"],
    test_size=0.2, random_state=42, stratify=data["label"]
)

# 4. Build the model: text -> numbers -> classifier
model = make_pipeline(
    TfidfVectorizer(lowercase=True, stop_words="english"),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)

# 5. Train the model
model.fit(X_train, y_train)

# 6. Test it on messages it has never seen
predictions = model.predict(X_test)
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
print(classification_report(y_test, predictions, target_names=["normal", "scam"]))

# 7. Save the trained model to a file
joblib.dump(model, "scam_model.joblib")

# 8. Try it on a custom message
sample = ["Congratulations! You won 10 lakh rupees. Click the link to claim your prize now"]
probability = model.predict_proba(sample)[0][1]
print("Scam probability:", round(probability * 100, 1), "%")