# app/security/audit_log.py
import datetime

class AuditLogger:
    def log_event(self, user_id: str, intent: str, proposal: str, status: str):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] USER: {user_id} | INTENT: {intent} | STATUS: {status} | PROPOSAL: {proposal}"
        
        # In Phase 1, we print to terminal. In Phase 4, we save to a Database.
        print(f"\n📝 [AUDIT]: {log_entry}\n")

audit_logger = AuditLogger()