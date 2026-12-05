import os
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

def train_priority_model():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "dataset.csv")
    models_dir = os.path.join(script_dir, "saved_models")
    os.makedirs(models_dir, exist_ok=True)

    df = pd.read_csv(csv_path)
    df["text"] = df["title"].fillna("") + " " + df["description"].fillna("") + " Category: " + df["category"].fillna("")

    X = df["text"]
    y = df["priority"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42, stratify=y)

    vectorizer = TfidfVectorizer(max_features=2500, ngram_range=(1, 2), stop_words='english')
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train_vec, y_train)

    preds = clf.predict(X_test_vec)
    print("=== Severity/Priority Classification Report ===")
    print(classification_report(y_test, preds))

    joblib.dump(vectorizer, os.path.join(models_dir, "priority_tfidf.pkl"))
    joblib.dump(clf, os.path.join(models_dir, "priority_model.pkl"))
    print("Severity/Priority model saved to saved_models/")

if __name__ == "__main__":
    train_priority_model()
