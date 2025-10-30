# context_extract.py
import re, spacy
nlp = spacy.load("en_core_web_sm")

SKILL_LIST = [
    "python", "java", "c++", "sql", "pandas", "numpy", "tensorflow",
    "pytorch", "ml", "machine learning", "deep learning", "nlp",
    "data analysis", "data visualization", "communication", "leadership",
    "problem solving", "teamwork", "adaptability", "time management",
    "aws", "react", "node", "docker", "kubernetes"
]

DEGREE_LIST = [
    "phd", "doctorate", "masters", "bachelors", "b.tech", "m.tech",
    "mba", "b.sc", "m.sc", "bca", "mca", "diploma"
]

IMPACT_TERMS = [
    "increased","reduced","improved","%","achieved","published","users",
    "led","optimized","built","deployed","managed"
]

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,;:/@+\-#%]', '', text)
    return text.strip()

def extract_entities(text: str):
    doc = nlp(text)
    entities = {"ORG":[],"GPE":[],"DATE":[]}
    for ent in doc.ents:
        if ent.label_ in entities:
            entities[ent.label_].append(ent.text)
    return entities

def extract_skills(text: str):
    text_lower = text.lower()
    return list({s for s in SKILL_LIST if s in text_lower})

def extract_experience(text: str):
    matches = re.findall(r'(\d+)\s*(?:years|yrs|year)', text.lower())
    years = [int(m) for m in matches]
    return f"{max(years)} years" if years else "Not specified"

def extract_education(text: str):
    t = text.lower()
    for d in DEGREE_LIST:
        if d in t:
            return d.upper()
    return "Not specified"

def extract_job_context(job_desc: str):
    jd = clean_text(job_desc)
    return {"required_skills": extract_skills(jd), "entities": extract_entities(jd)}

def extract_resume_context(resume_text: str):
    r = clean_text(resume_text)
    return {
        "skills": extract_skills(r),
        "education": extract_education(r),
        "experience": extract_experience(r),
        "entities": extract_entities(r)
    }

def identify_missing_skills(resume_skills, jd_skills):
    return [s for s in jd_skills if s not in resume_skills]
