# excellence_score.py
from context_extract import IMPACT_TERMS, SKILL_LIST

RARE_SKILLS = ["reinforcement learning","graph neural networks","quantum computing","docker","kubernetes"]

def compute_excellence_score(resume_text: str):
    text_lower = resume_text.lower()
    rare_skills = [s for s in RARE_SKILLS if s in text_lower]
    impact_terms = [t for t in IMPACT_TERMS if t in text_lower]

    score = min(len(rare_skills)*0.15 + len(impact_terms)*0.05,1.0)
    score = max(score, 0.05) if rare_skills or impact_terms else score  # baseline boost
    return {"excellence_score": round(score,2), "impact_terms": impact_terms, "rare_skills": rare_skills}
