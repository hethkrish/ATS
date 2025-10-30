# resume_relevance.py
from sentence_transformers import SentenceTransformer, util
import torch
from context_extract import SKILL_LIST
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

MODEL_NAME = "all-mpnet-base-v2"
model = SentenceTransformer(MODEL_NAME)

def get_embedding(text: str):
    if not text.strip():
        return torch.zeros(model.get_sentence_embedding_dimension())
    return model.encode(text, convert_to_tensor=True, normalize_embeddings=True)

def preprocess(text: str):
    words = text.lower().split()
    filtered = [w for w in words if w not in ENGLISH_STOP_WORDS]
    return " ".join(filtered)

def compute_similarity(vec1, vec2):
    return float(util.cos_sim(vec1, vec2).item())

def compute_section_alignment(resume_sections: dict, job_description: str):
    job_text_proc = preprocess(job_description)
    job_vec = get_embedding(job_text_proc)
    jd_words = set(job_text_proc.split())
    section_scores = {}

    for section, text in resume_sections.items():
        text_proc = preprocess(text)
        sec_vec = get_embedding(text_proc)
        sim = compute_similarity(job_vec, sec_vec)

        resume_words = set(text_proc.split())
        jd_match_ratio = len(resume_words & jd_words) / (len(jd_words)+1)

        overlap = sum(1 for kw in SKILL_LIST if kw in text.lower() and kw in job_description.lower())
        boost_factor = min(overlap*0.02, 0.15)

        adjusted_sim = min((sim*0.7 + jd_match_ratio*0.3)*(1+boost_factor), 0.9)
        section_scores[section] = round(adjusted_sim,3)

    return section_scores

def compute_weighted_fit(section_scores: dict):
    if not section_scores:
        return {"fit_score": 0.0, "section_breakdown": {}}

    weights = {
        "experience": 30, "skills": 25, "projects": 20, "certifications": 10,
        "education": 5, "summary": 5, "achievements": 5, "full_resume": 10
    }

    total_weight = sum([weights.get(sec.lower(),5) for sec in section_scores])
    weighted_sum = sum([section_scores[sec]*weights.get(sec.lower(),5) for sec in section_scores])
    breakdown = {sec: round(score*100,2) for sec, score in section_scores.items()}

    fit_score = round((weighted_sum/total_weight)*100,2) if total_weight>0 else 0
    fit_score = min(fit_score, 100)
    return {"fit_score": fit_score, "section_breakdown": breakdown}
