import os
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

def train_category_model():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "dataset.csv")
    models_dir = os.path.join(script_dir, "saved_models")
    os.makedirs(models_dir, exist_ok=True)

    df = pd.read_csv(csv_path)
    # Combine title and description for richer context
    df["text"] = df["title"].fillna("") + " " + df["description"].fillna("")

    X = df["text"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42, stratify=y)

    vectorizer = TfidfVectorizer(max_features=2500, ngram_range=(1, 2), stop_words='english')
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = LogisticRegression(max_iter=1000, C=1.5)
    clf.fit(X_train_vec, y_train)

    preds = clf.predict(X_test_vec)
    print("=== Category Classification Report ===")
    print(classification_report(y_test, preds))

    joblib.dump(vectorizer, os.path.join(models_dir, "category_tfidf.pkl"))
    joblib.dump(clf, os.path.join(models_dir, "category_model.pkl"))
    print("Category classification model saved to saved_models/")

if __name__ == "__main__":
    train_category_model()
