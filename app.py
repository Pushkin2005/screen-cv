import streamlit as st
import pandas as pd
from config import OPENAI_API_KEY, LLM_MODEL, DATABASE_PATH, SHORTLIST_SCORE_THRESHOLD
from pdf_parser import ResumeParser
from database import DatabaseHandler
from llm_screener import LLMScreener

st.set_page_config(page_title="Smart Resume Screener", page_icon="🎯", layout="wide")

db = DatabaseHandler(DATABASE_PATH)

st.title("🎯 Smart Resume Screener")
st.caption("AI-powered resume parser, candidate matcher, and recruiter evaluation dashboard.")

# Sidebar Controls
st.sidebar.header("⚙️ Settings")
api_key = st.sidebar.text_input("OpenAI API Key", value=OPENAI_API_KEY, type="password")
selected_model = st.sidebar.selectbox("LLM Model", [LLM_MODEL, "gpt-4o", "gpt-3.5-turbo"], index=0)
threshold = st.sidebar.slider("Shortlist Threshold (1-10)", 1.0, 10.0, SHORTLIST_SCORE_THRESHOLD, 0.5)

screener = LLMScreener(api_key=api_key, model_name=selected_model)

tabs = st.tabs(["📄 Resume Screening", "🏆 Shortlisted Candidates", "📊 Database Records"])

# Tab 1: Upload & Process
with tabs[0]:
    st.header("Upload Resumes & Job Description")
    col1, col2 = st.columns([1, 1])

    with col1:
        job_title = st.text_input("Target Job Position", value="Senior Software Engineer")
        job_description = st.text_area(
            "Job Description", 
            height=200, 
            placeholder="Paste job description, skills required, and duties..."
        )

    with col2:
        uploaded_files = st.file_uploader(
            "Upload Candidate Resumes (PDF / TXT)", 
            type=["pdf", "txt"], 
            accept_multiple_files=True
        )

    if st.button("🚀 Analyze & Screen Resumes", type="primary"):
        if not job_description.strip():
            st.error("Please enter a valid Job Description before screening.")
        elif not uploaded_files:
            st.error("Please upload at least one candidate resume.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()

            for idx, file in enumerate(uploaded_files):
                status_text.text(f"Parsing resume {file.name}...")
                parsed_data = ResumeParser.parse(file, file.name)
                
                resume_id = db.save_resume(parsed_data)

                status_text.text(f"Evaluating candidate {parsed_data['candidate_name']} using LLM...")
                eval_result = screener.evaluate_resume(parsed_data["raw_text"], job_description)

                db.save_evaluation(resume_id, job_title, job_description, eval_result)
                progress_bar.progress((idx + 1) / len(uploaded_files))

            status_text.text("Screening Complete!")
            st.success("Successfully parsed resumes and updated evaluation records.")

# Tab 2: Shortlist Dashboard
with tabs[1]:
    st.header("Shortlisted Candidate Profiles")
    records = db.fetch_all_evaluations()

    if not records:
        st.info("No candidates screened yet. Upload resumes to generate evaluations.")
    else:
        df = pd.DataFrame(records)
        shortlisted_df = df[df["match_score"] >= threshold]

        st.metric(
            label="Total Screened Candidates", 
            value=len(df), 
            delta=f"{len(shortlisted_df)} Shortlisted (Score ≥ {threshold})"
        )

        for _, row in shortlisted_df.iterrows():
            with st.expander(f"⭐ {row['candidate_name']} — Score: {row['match_score']}/10 ({row['fit_verdict']})"):
                c1, c2 = st.columns(2)
                with c1:
                    st.write(f"**Email:** {row['email']}")
                    st.write(f"**Phone:** {row['phone']}")
                    st.write(f"**Extracted Skills:** {row['skills']}")
                with c2:
                    st.write(f"**Key Strengths:** {row['strengths']}")
                    st.write(f"**Gaps:** {row['gaps']}")

                st.subheader("Match Justification")
                st.write(row["justification"])

# Tab 3: Historical Records
with tabs[2]:
    st.header("All Screening Records")
    if records:
        df = pd.DataFrame(records)
        st.dataframe(
            df[["resume_id", "candidate_name", "email", "job_title", "match_score", "fit_verdict", "evaluated_at"]],
            use_container_width=True
        )
    else:
        st.info("Database contains no saved candidate records.")