# app.py
import streamlit as st, os, uuid
from parser import parse_resume
from context_extract import extract_resume_context, extract_job_context
from resume_relevance_scr import compute_section_alignment, compute_weighted_fit
from excelence_score import compute_excellence_score
from classifier import classify_candidate

st.set_page_config(page_title="Ultimate ATS v2", layout="wide")
st.title("🚀 Ultimate ATS Resume Analyzer v2")

resume_file = st.sidebar.file_uploader("Upload Resume (PDF/DOCX)", type=["pdf","docx"])
jd_file = st.sidebar.file_uploader("Upload JD (TXT/PDF/DOCX)", type=["txt","pdf","docx"])
analyze_button = st.sidebar.button("Analyze Resume")

def read_jd_file(file):
    from parser import extract_text_from_file
    if file.type == "text/plain":
        return str(file.read(), "utf-8")
    else:
        return extract_text_from_file(file)

if analyze_button:
    if resume_file and jd_file:
        jd_text = read_jd_file(jd_file)
        job_context = extract_job_context(jd_text)

        temp_name = f"temp_{uuid.uuid4()}.{resume_file.name.split('.')[-1]}"
        with open(temp_name, "wb") as f: f.write(resume_file.read())

        parsed = parse_resume(temp_name)
        resume_text, resume_sections = parsed["raw_text"], parsed["sections"]

        section_scores = compute_section_alignment(resume_sections, jd_text)
        fit_result = compute_weighted_fit(section_scores)
        excellence_result = compute_excellence_score(resume_text)
        final_result = classify_candidate(fit_result["fit_score"], excellence_result["excellence_score"], resume_text)

        final_result.update({
            "section_breakdown": fit_result["section_breakdown"],
            "impact_terms": excellence_result["impact_terms"],
            "rare_skills": excellence_result["rare_skills"]
        })

        st.subheader("✅ Resume Analysis Result")
        st.write(f"**Classification:** {final_result['classification']}")
        st.write(f"**Final Score:** {final_result['final_score']}")
        st.write(f"**Fit Score:** {final_result['fit_score']} | **Excellence Score:** {final_result['excellence_score']}")
        st.write(f"**Confidence:** {final_result['confidence']} | Boost: {final_result['boost']}")
        st.write(f"**Recommended Action:** {final_result['recommended_action']}")
        st.write("**Section Breakdown:**"); st.json(final_result["section_breakdown"])
        st.write("**Impact Terms Detected:**", ", ".join(final_result["impact_terms"]) if final_result["impact_terms"] else "None")
        st.write("**Rare Skills Detected:**", ", ".join(final_result["rare_skills"]) if final_result["rare_skills"] else "None")

        os.remove(temp_name)
    else:
        st.warning("Please upload both Resume and JD.")
