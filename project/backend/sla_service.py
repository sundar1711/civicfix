from datetime import datetime, timedelta
from db_config import db_manager

class SLAService:
    @staticmethod
    def calculate_target_resolution_time(priority, created_at=None):
        if created_at is None:
            created_at = datetime.now()
            
        sla_hours = {
            "Critical": 0.5,   # 30 mins
            "High": 2.0,      # 2 hours
            "Medium": 8.0,    # 8 hours
            "Low": 24.0       # 24 hours
        }
        hours = sla_hours.get(priority, 8.0)
        return created_at + timedelta(hours=hours)

    @staticmethod
    def check_and_escalate_overdue(conn):
        """Checks for overdue tickets and escalates status."""
        cursor = conn.cursor()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ph = "?" if db_manager.use_sqlite else "%s"

        try:
            # Query open tickets past target resolution time
            query_overdue = f"""
                SELECT id, title, priority, target_resolution_time, status
                FROM complaints
                WHERE status IN ('New', 'Assigned', 'In-Progress')
                  AND target_resolution_time < {ph}
                  AND is_overdue = 0
            """
            cursor.execute(query_overdue, (now_str,))
            
            overdue_tickets = cursor.fetchall()
            if not overdue_tickets:
                return []

            # Normalize row dictionaries
            if not isinstance(overdue_tickets[0], dict):
                fields = [column[0] for column in cursor.description]
                overdue_tickets = [dict(zip(fields, r)) for r in overdue_tickets]

            escalated_ids = []
            for ticket in overdue_tickets:
                cid = ticket['id']
                old_status = ticket['status']
                
                cursor.execute(f"UPDATE complaints SET is_overdue = 1, status = 'Overdue' WHERE id = {ph}", (cid,))
                cursor.execute(f"INSERT INTO status_log (complaint_id, old_status, new_status, changed_by) VALUES ({ph}, {ph}, 'Overdue', 'Automated SLA Escalation Engine')", (cid, old_status))
                escalated_ids.append(cid)

            if db_manager.use_sqlite:
                conn.commit()

            return escalated_ids
        except Exception as e:
            print(f"[SLA Service] Error escalating overdue tickets: {e}")
            return []

sla_service = SLAService()
