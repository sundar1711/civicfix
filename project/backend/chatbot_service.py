import os
import json
import requests
from dotenv import load_dotenv
from db_config import db_manager

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

class ChatbotService:
    def __init__(self):
        self.gemini_available = bool(GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE")
        if self.gemini_available:
            print("[Chatbot Service] Gemini API key configured.")
        else:
            print("[Chatbot Service] GEMINI_API_KEY not set. Using database-grounded rule engine.")

    def process_chat(self, user_role, user_id, message, db_conn, lang="en"):
        clean_msg = message.strip()
        
        # 1. Fetch live database snapshot for grounding
        context_data = self._fetch_db_context(db_conn, user_role, user_id, clean_msg)
        
        # 2. If Gemini API key is available, query Gemini REST API directly
        if self.gemini_available:
            try:
                reply = self._query_gemini_api(clean_msg, user_role, context_data, lang)
                if reply:
                    self._log_chat(db_conn, user_id, user_role, clean_msg, reply)
                    return reply
            except Exception as e:
                print(f"[Chatbot Service] Gemini REST API call warning: {e}. Using DB rule fallback.")

        # 3. Grounded Fallback Engine
        reply = self._grounded_fallback(clean_msg, user_role, user_id, context_data, lang)
        self._log_chat(db_conn, user_id, user_role, clean_msg, reply)
        return reply

    def _fetch_db_context(self, conn, user_role, user_id, message):
        cursor = conn.cursor()
        context = {}
        ph = "?" if db_manager.use_sqlite else "%s"

        try:
            if user_role == "Admin":
                cursor.execute("SELECT status, count(*) as count FROM complaints GROUP BY status")
                status_counts = cursor.fetchall()

                cursor.execute("SELECT name, category, current_workload, availability, location FROM staff")
                staff_info = cursor.fetchall()

                cursor.execute("""
                    SELECT c.id, c.title, c.category, c.priority, c.status, c.location, c.created_at, 
                           s.name as staff_name, c.assignment_reason, c.is_overdue
                    FROM complaints c 
                    LEFT JOIN staff s ON c.assigned_staff_id = s.id
                    ORDER BY c.id DESC LIMIT 30
                """)
                recent_complaints = cursor.fetchall()

                context = {
                    "status_counts": status_counts,
                    "staff_info": staff_info,
                    "recent_complaints": recent_complaints
                }
            else:
                cursor.execute(f"""
                    SELECT c.id, c.title, c.category, c.priority, c.status, c.location, c.created_at, 
                           s.name as staff_name, c.suggested_action, c.is_overdue
                    FROM complaints c 
                    LEFT JOIN staff s ON c.assigned_staff_id = s.id
                    WHERE c.user_id = {ph}
                    ORDER BY c.id DESC LIMIT 15
                """, (user_id,))
                user_complaints = cursor.fetchall()
                context = {"user_complaints": user_complaints}
        except Exception as e:
            print(f"[Chatbot Service] Error fetching context: {e}")

        return context

    def _query_gemini_api(self, message, user_role, context_data, lang):
        lang_instruction = "Respond in clear English." if lang == "en" else "Respond in fluent, natural Tamil language (தமிழ்)."
        
        system_prompt = f"""
        You are the official AI Assistant for Virudhunagar Hindu Nadars' Senthikumara Nadar College (VHNSNC) Complaint & Maintenance Portal.
        {lang_instruction}

        CRITICAL RULE: You MUST ground every answer strictly in the provided live database context below. DO NOT invent or hallucinate complaints, staff names, or statuses.

        Role of User: {user_role}
        Live Database Context:
        {json.dumps(context_data, default=str, indent=2)}

        User Message: "{message}"

        Provide a concise, helpful, and professional answer based ONLY on the context. If details are missing, politely inform the user based on the DB records.
        """

        models_to_try = [
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}",
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}",
            f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        ]

        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [{"text": system_prompt}]
            }]
        }

        for url in models_to_try:
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "").strip()
            except Exception:
                pass
        return None

    def _grounded_fallback(self, message, user_role, user_id, context_data, lang):
        msg_lower = message.lower()
        is_ta = (lang == "ta")

        if user_role == "Admin":
            if "workload" in msg_lower or "highest workload" in msg_lower or "சுமை" in msg_lower:
                staff_info = context_data.get("staff_info", [])
                if staff_info:
                    sorted_staff = sorted(staff_info, key=lambda x: x.get('current_workload', 0), reverse=True)
                    top = sorted_staff[0]
                    if is_ta:
                        return f"தற்போது அதிக பணியுடைய பராமரிப்பு பணியாளர்: **{top['name']}** ({top['category']}) - {top['current_workload']} தீவிர புகார்கள்."
                    return f"The maintenance staff member with the highest workload is **{top['name']}** ({top['category']}) with {top['current_workload']} active tasks."

            if "electrical" in msg_lower or "மின்சார" in msg_lower:
                elec_tickets = [c for c in context_data.get("recent_complaints", []) if c.get("category") == "Electrical"]
                unresolved = [c for c in elec_tickets if c.get("status") not in ["Resolved"]]
                count = len(unresolved)
                if is_ta:
                    return f"கடந்த தரவுப்பதிவில் **{count}** தீர்க்கப்படாத மின்சார புகார்கள் உள்ளன."
                return f"Found **{count}** unresolved electrical complaints in recent records."

            if "why" in msg_lower and "assigned" in msg_lower:
                recent = context_data.get("recent_complaints", [])
                for r in recent:
                    reason = r.get("assignment_reason")
                    if reason:
                        if is_ta:
                            return f"புகார் #{r['id']} ஒதுக்கீடு காரணம்: {reason}"
                        return f"Complaint #{r['id']} assignment rationale: {reason}"

            counts = context_data.get("status_counts", [])
            summary_str = ", ".join([f"{c.get('status')}: {c.get('count')}" for c in counts])
            if is_ta:
                return f"வணக்கம் நிர்வாகி! தற்போதைய நேரலை புகார்கள் நிலை: {summary_str if summary_str else 'தகவல் இல்லை'}."
            return f"Hello Admin! Current live database snapshot: {summary_str if summary_str else 'No active complaints'}. How can I assist you with maintenance analytics?"

        else:
            user_complaints = context_data.get("user_complaints", [])
            import re
            digits = re.findall(r'\d+', message)
            if digits:
                target_id = int(digits[0])
                match = next((c for c in user_complaints if c.get('id') == target_id), None)
                if match:
                    st = match.get('status')
                    staff = match.get('staff_name', 'Assigned technician')
                    if is_ta:
                        return f"உங்கள் புகார் **#{match['id']}** ({match['title']}) நிலை: **{st}**. ஒதுக்கப்பட்ட பணியாளர்: **{staff}**."
                    return f"Your complaint **#{match['id']}** ({match['title']}) is currently **{st}**. Assigned staff: **{staff}**."

            if user_complaints:
                latest = user_complaints[0]
                if is_ta:
                    return f"உங்கள் சமீபத்திய புகார் **#{latest['id']}** ({latest['title']}) தற்போதைய நிலை: **{latest['status']}**."
                return f"Your latest complaint **#{latest['id']}** ({latest['title']}) is currently **{latest['status']}**."

            if is_ta:
                return "வணக்கம்! நீங்கள் பதிவு செய்த புகாரின் எண்ணை (Ticket ID) தட்டச்சு செய்தால், அதன் நேரலை நிலையை உங்களுக்கு கூறுகிறேன்."
            return "Hello! Please share your Complaint ID (e.g. #101) and I will look up its live status for you right away."

    def _log_chat(self, conn, user_id, user_role, message, reply):
        try:
            cursor = conn.cursor()
            ph = "?" if db_manager.use_sqlite else "%s"
            cursor.execute(f"""
                INSERT INTO chat_logs (user_id, user_role, message, reply)
                VALUES ({ph}, {ph}, {ph}, {ph})
            """, (user_id, user_role, message, reply))
            if db_manager.use_sqlite: conn.commit()
        except Exception:
            pass

chatbot_service = ChatbotService()
