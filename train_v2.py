import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report
import joblib
from india_data import SCAM_MESSAGES, SAFE_MESSAGES
from india_data import SCAM_MESSAGES, SAFE_MESSAGES
from india_data_extra import EXTRA_SCAM, EXTRA_SAFE

# 1. Load the old UK dataset
uk = pd.read_csv("data/SMSSpamCollection", sep="\t", names=["label", "text"])
uk["label"] = uk["label"].map({"ham": 0, "spam": 1})

# 2. Load our Indian messages into a table
india = pd.DataFrame({
    "text": SCAM_MESSAGES + EXTRA_SCAM + SAFE_MESSAGES + EXTRA_SAFE,
    "label": [1] * (len(SCAM_MESSAGES) + len(EXTRA_SCAM)) + [0] * (len(SAFE_MESSAGES) + len(EXTRA_SAFE)),
})

# 3. Split BOTH datasets into training (80%) and test (20%)
uk_train, uk_test = train_test_split(uk, test_size=0.2, random_state=42, stratify=uk["label"])
in_train, in_test = train_test_split(india, test_size=0.2, random_state=42, stratify=india["label"])

# 4. Our Indian data is small, so repeat it 5 times so the model pays attention to it
in_train_boosted = pd.concat([in_train] * 5, ignore_index=True)
train = pd.concat([uk_train, in_train_boosted], ignore_index=True)

# 5. Build and train the model (ngram_range lets it learn word pairs like "account blocked")
model = make_pipeline(
    TfidfVectorizer(lowercase=True, ngram_range=(1, 2)),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)
model.fit(train["text"], train["label"])

# 6. Test separately on UK messages and Indian messages
print("=== UK test messages ===")
print(classification_report(uk_test["label"], model.predict(uk_test["text"]),
                            target_names=["normal", "scam"]))
print("=== Indian test messages ===")
print(classification_report(in_test["label"], model.predict(in_test["text"]),
                            target_names=["normal", "scam"]))

# 7. Save the improved model (replaces the old one)
joblib.dump(model, "scam_model.joblib")
print("Saved improved model.")