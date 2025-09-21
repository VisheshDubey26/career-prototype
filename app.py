# app.py
import streamlit as st
import pdfplumber
import re
import json
from io import StringIO

st.set_page_config(page_title="Career & Skills Advisor", layout="centered")
st.title("Personalized Career & Skills Advisor — Student MVP")
st.write("Upload resume (.pdf/.txt) or paste text. The app extracts skills, maps career paths, and gives a 2-week learning plan.")

# --- Simple skill list and mapping (small sample; extend for real app) ---
SKILL_LIST = [
    "python","java","c++","sql","javascript","html","css",
    "react","node","tensorflow","pytorch","machine learning",
    "data analysis","pandas","numpy","git","linux","cloud","aws",
    "docker","kubernetes","nlp","computer vision","sql","rest api",
    "communication","problem solving","presentation"
]

CAREER_MAP = {
    "Data Scientist": ["python","pandas","numpy","machine learning","sql","data analysis","tensorflow","pytorch"],
    "Frontend Developer": ["javascript","html","css","react"],
    "Backend Developer": ["node","python","java","sql","rest api","docker"],
    "DevOps Engineer": ["linux","docker","kubernetes","aws","git"],
    "ML Engineer": ["python","machine learning","tensorflow","pytorch","docker"],
    "QA / SDET": ["python","java","git","rest api","automation"],
    "Product Manager": ["communication","presentation","problem solving"]
}

def extract_text_from_pdf(uploaded_file):
    txt = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            txt += page.extract_text() or ""
    return txt

def simple_skill_extract(text):
    text_lower = text.lower()
    found = set()
    for skill in SKILL_LIST:
        # use word boundary for safer matching
        if re.search(r"\b" + re.escape(skill) + r"\b", text_lower):
            found.add(skill)
    return sorted(found)

def map_careers(skills):
    # score careers by overlap count
    scores = []
    for career, reqs in CAREER_MAP.items():
        overlap = len(set(reqs) & set(skills))
        scores.append((career, overlap, reqs))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores

def compute_gaps(skills, career_reqs):
    missing = [s for s in career_reqs if s not in skills]
    # prioritize technical missing skills
    return missing[:5]

def generate_2week_plan(missing_skills):
    # simple plan: 10 working days, each day a focused task
    days = []
    tasks = [
        f"Learn fundamentals of {s} (2 hours) + practice (1 project exercise)" for s in missing_skills
    ]
    # Fill days with repeated tasks if less than 10
    i = 0
    for d in range(1, 11):
        task = tasks[i % max(1, len(tasks))]
        days.append((d, task))
        i += 1
    return days

# --- UI ---
col1, col2 = st.columns([3,1])
with col1:
    uploaded = st.file_uploader("Upload resume (PDF or .txt)", type=["pdf","txt"])
    text_input = st.text_area("Or paste resume / profile text here", height=200)
with col2:
    st.markdown("*Quick tips*")
    st.markdown("- Paste GitHub links or project bullets for better suggestions.")
    st.markdown("- Use keywords like 'pandas', 'react', 'machine learning' in resume.")

full_text = ""
if uploaded:
    if uploaded.type == "application/pdf":
        full_text = extract_text_from_pdf(uploaded)
    else:
        full_text = uploaded.getvalue().decode("utf-8")
if text_input.strip():
    full_text += "\n" + text_input

if st.button("Analyze Profile"):
    if not full_text.strip():
        st.warning("Please upload or paste your resume/profile text.")
    else:
        skills = simple_skill_extract(full_text)
        st.subheader("Detected skills")
        if skills:
            st.write(", ".join(skills))
        else:
            st.write("No skills detected from the small sample list. Try adding keywords like 'python', 'react', 'sql' in your pasted text.")

        career_scores = map_careers(skills)
        st.subheader("Top career recommendations")
        top3 = career_scores[:3]
        for career, score, reqs in top3:
            st.markdown(f"{career}** — match score: {score}/{len(reqs)}")
            st.write("Key required skills: " + ", ".join(reqs))
            gaps = compute_gaps(skills, reqs)
            if gaps:
                st.write("Top skill gaps:", ", ".join(gaps))
            else:
                st.write("No major gaps detected!")

        # Choose top career to create plan
        best_career, best_score, best_reqs = top3[0]
        st.subheader(f"Personalized 2-week plan for → {best_career}")
        missing = compute_gaps(skills, best_reqs)
        if missing:
            plan = generate_2week_plan(missing)
            st.write("Focus on these top skills:", ", ".join(missing))
            for day, task in plan:
                st.write(f"Day {day}: {task}")
        else:
            st.write("You already have the core skills for this role. Focus on deep projects and interview prep.")

        # Simple export
        st.download_button("Download one-page report (txt)", data=f"Skills: {skills}\nTop career: {best_career}\nGaps: {missing}", file_name="advisor_report.txt")