
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
)

st.title("AI Resume Analyzer & Job Matching Agent")
st.caption("AI-powered resume analysis and career recommendations")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Resume Analyzer", "Analysis History"],
)


if page == "Resume Analyzer":

    st.header("Analyze Your Resume")

    resume = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx"],
    )

    job_description = st.text_area(
        "Paste the Job Description",
        height=250,
        placeholder="Paste the complete job description here...",
    )

    if st.button("Analyze Resume", type="primary"):

        if resume is None:
            st.error("Please upload your resume.")

        elif not job_description.strip():
            st.error("Please enter a job description.")

        else:

            try:
                with st.spinner(
                    "AI agent is analyzing your resume..."
                ):

                    files = {
                        "resume": (
                            resume.name,
                            resume.getvalue(),
                            resume.type,
                        )
                    }

                    data = {
                        "job_description": job_description,
                    }

                    response = requests.post(
                        f"{API_URL}/analyze",
                        files=files,
                        data=data,
                        timeout=180,
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.success("Resume analysis completed!")

                    st.subheader("Candidate Overview")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Candidate",
                        result["candidate_name"],
                    )

                    col2.metric(
                        "Target Role",
                        result["job_title"],
                    )

                    col3.metric(
                        "Overall Match",
                        f'{result["overall_match_score"]}%',
                    )

                    st.subheader("Match Scores")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Semantic Similarity",
                        f'{result["semantic_similarity_score"]}%',
                    )

                    col2.metric(
                        "Skill Match",
                        f'{result["skill_match_score"]}%',
                    )

                    st.progress(
                        max(
                            0.0,
                            min(
                                result["overall_match_score"] / 100,
                                1.0,
                            ),
                        )
                    )

                    st.subheader("Skills Found")

                    if result["skills_found"]:
                        st.success(
                            ", ".join(result["skills_found"])
                        )
                    else:
                        st.info("No matching required skills found.")

                    st.subheader("Missing Skills")

                    if result["missing_skills"]:
                        st.warning(
                            ", ".join(result["missing_skills"])
                        )
                    else:
                        st.success("No missing required skills!")

                    st.subheader("Relevant Experience")

                    for item in result["relevant_experience"]:
                        st.write(f"• {item}")

                    st.subheader("Education")

                    for item in result["education"]:
                        st.write(f"• {item}")

                    st.subheader("Projects")

                    for item in result["projects"]:
                        st.write(f"• {item}")

                    st.subheader("Suggested Improvements")

                    for item in result["suggested_improvements"]:
                        st.write(f"• {item}")

                    st.subheader("Interview Questions")

                    for index, question in enumerate(
                        result["interview_questions"],
                        start=1,
                    ):

                        with st.expander(
                            f'{index}. {question["skill"]}: {question["question"]}'
                        ):
                            st.write(
                                f'**Focus tip:** {question["focus_tip"]}'
                            )

                    st.subheader("AI Career Verdict")

                    st.info(result["summary_verdict"])

                    st.caption(
                        f'Analysis Record ID: {result["record_id"]}'
                    )

                    st.download_button(
                        "Download Analysis JSON",
                        data=response.text,
                        file_name="resume_analysis.json",
                        mime="application/json",
                    )

                else:
                    try:
                        error_message = response.json().get(
                            "detail",
                            "Analysis failed.",
                        )
                    except ValueError:
                        error_message = "Analysis failed."

                    st.error(error_message)

            except requests.RequestException as error:
                st.error(f"Could not connect to backend: {error}")


elif page == "Analysis History":

    st.header("Previous Resume Analyses")

    if st.button("Refresh History"):

        try:
            response = requests.get(
                f"{API_URL}/history",
                timeout=15,
            )

            response.raise_for_status()

            history = response.json()

            if history:
                st.dataframe(
                    history,
                    use_container_width=True,
                )
            else:
                st.info("No previous analyses found.")

        except requests.RequestException as error:
            st.error(f"Unable to load history: {error}")
