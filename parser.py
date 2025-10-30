# parser.py
import re, os
from pdfminer.high_level import extract_text as pdf_extract
import docx2txt

SECTION_HEADERS = [
    "summary", "about", "education", "experience",
    "projects", "certifications", "skills", "achievements",
    "work history", "professional experience", "career highlights"
]

def extract_text_from_file(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return pdf_extract(file_path)
    elif ext in [".docx", ".doc"]:
        return docx2txt.process(file_path)
    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,;:/@+\-#%]', '', text)
    return text.strip()

def split_sections(text: str):
    original_text = text
    lower_text = text.lower()
    sections = {}
    pattern = "|".join([fr"\b{h}\b[:\-]?" for h in SECTION_HEADERS])
    parts = re.split(f"({pattern})", lower_text)

    current_section = None
    index = 0
    for part in parts:
        part = part.strip()
        if not part:
            continue
        part_clean = part.rstrip(":-").strip()
        if part_clean in SECTION_HEADERS:
            current_section = part_clean
            sections[current_section] = ""
            index = original_text.lower().find(part, index) + len(part)
        elif current_section:
            next_index = original_text.lower().find(part, index)
            if next_index != -1:
                section_text = original_text[index:next_index]
                sections[current_section] += " " + section_text.strip()
                index = next_index + len(part)
            else:
                sections[current_section] += " " + part

    if not sections:
        sections["full_resume"] = text

    return {k: v.strip() for k, v in sections.items() if v.strip()}

def parse_resume(file_path: str):
    raw_text = extract_text_from_file(file_path)
    cleaned = clean_text(raw_text)
    sections = split_sections(cleaned)
    return {"raw_text": cleaned, "sections": sections}
