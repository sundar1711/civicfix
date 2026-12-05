import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_DIR, "model_training", "saved_models")

class MLService:
    def __init__(self):
        self.cat_tfidf = None
        self.cat_model = None
        self.prio_tfidf = None
        self.prio_model = None
        self._load_models()

    def _load_models(self):
        try:
            cat_tfidf_path = os.path.join(MODELS_DIR, "category_tfidf.pkl")
            cat_model_path = os.path.join(MODELS_DIR, "category_model.pkl")
            prio_tfidf_path = os.path.join(MODELS_DIR, "priority_tfidf.pkl")
            prio_model_path = os.path.join(MODELS_DIR, "priority_model.pkl")

            if os.path.exists(cat_tfidf_path) and os.path.exists(cat_model_path):
                self.cat_tfidf = joblib.load(cat_tfidf_path)
                self.cat_model = joblib.load(cat_model_path)

            if os.path.exists(prio_tfidf_path) and os.path.exists(prio_model_path):
                self.prio_tfidf = joblib.load(prio_tfidf_path)
                self.prio_model = joblib.load(prio_model_path)
                
            print("[ML Service] ML models loaded successfully.")
        except Exception as e:
            print(f"[ML Service] Model loading warning: {e}. Falling back to rule heuristics.")

    def predict_complaint_details(self, title, description, user_category=None):
        text = f"{title} {description}".strip()

        # Predict Category
        predicted_category = "Other"
        if self.cat_model and self.cat_tfidf:
            vec = self.cat_tfidf.transform([text])
            predicted_category = self.cat_model.predict(vec)[0]

        category = user_category if user_category else predicted_category

        # Predict Priority
        predicted_priority = "Medium"
        if self.prio_model and self.prio_tfidf:
            prio_text = f"{text} Category: {category}"
            vec = self.prio_tfidf.transform([prio_text])
            predicted_priority = self.prio_model.predict(vec)[0]
        else:
            # Rule fallback
            lower_text = text.lower()
            if any(k in lower_text for k in ["spark", "fire", "smoke", "burst", "overflow", "emergency", "vibration"]):
                predicted_priority = "Critical"
            elif any(k in lower_text for k in ["not working", "broken", "offline", "leak", "jammed"]):
                predicted_priority = "High"
            elif any(k in lower_text for k in ["noise", "flicker", "slow", "odor"]):
                predicted_priority = "Medium"
            else:
                predicted_priority = "Low"

        # SLA Target Resolution Hours
        sla_hours_map = {
            "Critical": 0.5,   # 30 mins
            "High": 2.0,      # 2 hours
            "Medium": 8.0,    # 8 hours
            "Low": 24.0       # 24 hours
        }
        target_hours = sla_hours_map.get(predicted_priority, 8.0)

        # Suggested Action Line
        suggested_action = self.generate_suggested_action(category, predicted_priority, text)

        return {
            "predicted_category": predicted_category,
            "final_category": category,
            "predicted_priority": predicted_priority,
            "target_resolution_hours": target_hours,
            "suggested_action": suggested_action
        }

    def generate_suggested_action(self, category, priority, text):
        actions = {
            "Electrical": "Inspect power module, isolate switchboard circuit breaker, and replace damaged components.",
            "Plumbing": "Shut local water inlet valve, clear pipe blockage, and re-seal leaking joints.",
            "Civil/Furniture": "Inspect structural stability, repair or re-anchor brackets, and tighten mounting fasteners.",
            "Network/IT": "Check physical Ethernet link, reboot access point/switch, and re-verify network configuration.",
            "Housekeeping": "Dispatch cleaning personnel immediately for deep sanitization, sweeping, and chemical wash.",
            "Lab Equipment": "Isolate power supply, inspect equipment calibration/fuses, and service internal rotor/components.",
            "Other": "Dispatch security/maintenance personnel for site inspection and immediate status update."
        }
        base_action = actions.get(category, "Dispatch maintenance technician to inspect and resolve issue.")
        if priority == "Critical":
            return f"[EMERGENCY PROTOCOL] {base_action}"
        return base_action

    def detect_duplicates(self, title, description, location, open_complaints):
        """Detect duplicate complaints using TF-IDF cosine similarity."""
        if not open_complaints:
            return []

        text = f"{title} {description}".strip()
        corpus = [text] + [f"{c['title']} {c['description']}" for c in open_complaints]

        vectorizer = TfidfVectorizer(stop_words='english')
        try:
            tfidf_matrix = vectorizer.fit_transform(corpus)
            sim_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        except Exception:
            return []

        duplicates = []
        for i, score in enumerate(sim_scores):
            comp = open_complaints[i]
            # High similarity check (>= 0.55 similarity or exact same location + similarity >= 0.4)
            is_same_location = (comp.get('location', '').strip().lower() == location.strip().lower())
            if score >= 0.55 or (is_same_location and score >= 0.35):
                duplicates.append({
                    "complaint_id": comp['id'],
                    "title": comp['title'],
                    "location": comp['location'],
                    "status": comp['status'],
                    "similarity_score": round(float(score), 2)
                })

        duplicates.sort(key=lambda x: x['similarity_score'], reverse=True)
        return duplicates

    def recommend_staff_assignment(self, category, priority, location, staff_list):
        """Intelligent staff assignment scoring based on category, workload, and location."""
        if not staff_list:
            return None, "No active maintenance staff available."

        best_staff = None
        highest_score = -100
        best_reason = ""

        loc_lower = location.lower()

        for s in staff_list:
            score = 0
            reasons = []

            # 1. Category Match (50 pts)
            s_cat = s.get('category', '')
            if s_cat.lower() == category.lower():
                score += 50
                reasons.append(f"{s_cat} specialist")
            elif any(c in s_cat.lower() for c in category.lower().split('/')):
                score += 35
                reasons.append(f"cross-skilled in {s_cat}")
            else:
                score += 10

            # 2. Workload Score (0-30 pts, lower workload = higher score)
            workload = s.get('current_workload', 0)
            workload_pts = max(0, 30 - (workload * 8))
            score += workload_pts
            reasons.append(f"lowest current workload ({workload} active tasks)")

            # 3. Location Proximity Score (0-20 pts)
            s_loc = s.get('location', '').lower()
            if s_loc and s_loc in loc_lower or loc_lower in s_loc:
                score += 20
                reasons.append(f"stationed nearest at {s.get('location')}")
            else:
                score += 5

            if score > highest_score:
                highest_score = score
                best_staff = s
                best_reason = f"Assigned to {s['name']} — {', '.join(reasons)}."

        return best_staff, best_reason

ml_service = MLService()
