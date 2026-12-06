# app/knowledge.py
from app import models

def save_fact(db, user_id, fact_text):
    new_fact = models.UserKnowledge(user_id=user_id, fact=fact_text)
    db.add(new_fact)
    db.commit()

def get_all_facts(db, user_id):
    facts = db.query(models.UserKnowledge).filter(models.UserKnowledge.user_id == user_id).all()
    return [f.fact for f in facts]