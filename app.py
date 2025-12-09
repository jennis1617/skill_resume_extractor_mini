import streamlit as st
import pdfplumber
import docx
import re
import pandas as pd
import os

# -----------------------------------------------
# UTILITY FUNCTIONS
# -----------------------------------------------

def extract_text_from_pdf(file):
    """Extract text from uploaded PDF resumes."""
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + " "
    return text

def extract_text_from_docx(file):
    """Extract text from uploaded DOCX resumes."""
    doc = docx.Document(file)
    return " ".join([para.text for para in doc.paragraphs])

def clean_text(text):
    """Basic cleaning."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text

# Skill vocabulary you can expand later
SKILLS = [
    "python", "java", "c++", "sql", "javascript",
    "machine learning", "deep learning", "nlp",
    "pandas", "numpy", "react", "node", "excel",
    "communication", "teamwork", "leadership",
    "django", "flask", "html", "css"
]

def extract_skills(text):
    """Extract known skills from resume text."""
    found = []
    for skill in SKILLS:
        if skill in text:
            found.append(skill)
    return list(set(found))

def match_score(resume_skills, job_skills):
    """Calculate match percentage."""
    if not job_skills:
        return 0
    matched = set(resume_skills) & set(job_skills)
    return int((len(matched) / len(job_skills)) * 100)

def extract_name(text):
    """Extract candidate name (simple heuristic)."""
    lines = text.split("\n")
    if len(lines) > 0:
        return lines[0].strip().title()
    return "Unknown"

# -----------------------------------------------
# STREAMLIT UI
# -----------------------------------------------

st.set_page_config(page_title="Resume Skill Matcher", layout="wide")

st.title("📄 Automated Resume Skill Extractor & Candidate Shortlister")
st.write("Upload multiple resumes + enter job description → get top matching candidates")

# Input section
uploaded_files = st.file_uploader("Upload resumes (PDF/DOCX)", type=["pdf", "docx"], accept_multiple_files=True)

job_description = st.text_area(
    "Paste the Job Description (JD)",
    placeholder="Enter the required skills for the job role"
)

btn = st.button("Process & Shortlist Candidates")

# -----------------------------------------------
# PROCESSING
# -----------------------------------------------

if btn:
    if not uploaded_files:
        st.warning("Please upload at least one resume.")
    elif not job_description.strip():
        st.warning("Please enter the job description.")
    else:
        job_desc_text = clean_text(job_description)
        job_skills = extract_skills(job_desc_text)

        st.subheader("🧩 Skills extracted from Job Description:")
        st.info(", ".join(job_skills) if job_skills else "No skills found in JD.")

        results = []

        for file in uploaded_files:
            # Extract text
            extension = os.path.splitext(file.name)[1].lower()

            if extension == ".pdf":
                text = extract_text_from_pdf(file)
            else:
                text = extract_text_from_docx(file)

            cleaned = clean_text(text)

            resume_skills = extract_skills(cleaned)
            score = match_score(resume_skills, job_skills)
            name = extract_name(text)

            results.append({
                "Candidate Name": name,
                "Resume File": file.name,
                "Skills Found": ", ".join(resume_skills),
                "Match %": score
            })

        df = pd.DataFrame(results).sort_values(by="Match %", ascending=False)

        st.subheader("📊 Candidate Ranking")
        st.dataframe(df, use_container_width=True)

        top = df.iloc[0]
        st.success(f"🎯 Best Match: **{top['Candidate Name']}** ({top['Match %']}% match)")

        st.download_button(
            "Download Results as CSV",
            df.to_csv(index=False),
            file_name="candidate_shortlist.csv",
            mime="text/csv"
        )
