import os
import json
import sqlite3
from datetime import datetime

# Import your modules
from parser import parse_resume
from context_extract import extract_resume_context, extract_job_context
from resume_relevance_scr import compute_section_alignment, compute_weighted_fit
from excelence_score import compute_excellence_score
from classifier import classify_candidate

DB_PATH = "data/resumes.sqlite3"
os.makedirs("data", exist_ok=True)

# Initialize SQLite database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluated_resumes (
            resume_id TEXT PRIMARY KEY,
            fit_score REAL,
            excellence_score REAL,
            final_score REAL,
            classification TEXT,
            confidence REAL,
            boost REAL,
            breakdown TEXT,
            impact_terms TEXT,
            rare_skills TEXT,
            recommended_action TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

# Save evaluation result to DB
def save_to_db(resume_id, result):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO evaluated_resumes
        (resume_id, fit_score, excellence_score, final_score, classification,
         confidence, boost, breakdown, impact_terms, rare_skills,
         recommended_action, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        resume_id,
        result["fit_score"],
        result["excellence_score"],
        result["final_score"],
        result["classification"],
        result["confidence"],
        result["boost"],
        json.dumps(result.get("section_breakdown", {})),
        json.dumps(result.get("impact_terms", [])),
        json.dumps(result.get("rare_skills", [])),
        result.get("recommended_action"),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

# Process a single resume
def process_resume(file_path, job_description, resume_id=None):
    if not resume_id:
        resume_id = os.path.splitext(os.path.basename(file_path))[0]

    # Parse resume
    parsed = parse_resume(file_path)
    resume_text = parsed["raw_text"]
    resume_sections = parsed["sections"]

    # Extract context (optional, can be used in future enhancements)
    resume_context = extract_resume_context(resume_text)
    job_context = extract_job_context(job_description)

    # Compute semantic fit
    section_scores = compute_section_alignment(resume_sections, job_description)
    fit_result = compute_weighted_fit(section_scores)

    # Compute excellence
    excellence_result = compute_excellence_score(resume_text)

    # Classify candidate
    final_result = classify_candidate(fit_result["fit_score"], excellence_result["excellence_score"], resume_text)

    # Merge results for storage
    final_result.update({
        "section_breakdown": fit_result["section_breakdown"],
        "impact_terms": excellence_result["impact_terms"],
        "rare_skills": excellence_result["rare_skills"]
    })

    # Save to DB
    save_to_db(resume_id, final_result)

    print(f"✅ Processed resume: {resume_id} | Classification: {final_result['classification']}")
    return final_result

# Batch processing folder of resumes
def process_folder(folder_path, job_description):
    results = []
    for file in os.listdir(folder_path):
        if file.lower().endswith((".pdf", ".docx")):
            file_path = os.path.join(folder_path, file)
            result = process_resume(file_path, job_description)
            results.append(result)
    return results

# Example usage
if __name__ == "__main__":
    init_db()
    job_desc = """
    We are hiring an AI Engineer with experience in NLP, transformers, LangChain, 
    and cloud deployment (Kubernetes/Docker). Must have strong Python and ML skills.
    """
    folder = "resumes/"
    process_folder(folder, job_desc)
