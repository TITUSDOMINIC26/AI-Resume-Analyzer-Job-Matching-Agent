
import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.agent import (
    extract_resume_and_jd,
    generate_agent_feedback,
    match_skills,
)
from app.database import get_history, init_db, save_analysis
from app.embeddings import compute_semantic_similarity
from app.parser import extract_resume_text
from app.schemas import AnalysisResult


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 5 * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("Database initialized.")
    yield


app = FastAPI(
    title="AI Resume Analyzer & Job Matching Agent",
    description="AI-powered resume analysis, semantic matching and career recommendations.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "AI Resume Analyzer API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running.",
    }


@app.get("/history")
def analysis_history(limit: int = 15):
    return get_history(limit)


@app.post("/analyze", response_model=AnalysisResult)
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
):

    if not resume.filename:
        raise HTTPException(
            status_code=400,
            detail="Please upload a resume.",
        )

    if not job_description or not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty.",
        )

    filename = resume.filename.lower()

    if not filename.endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported.",
        )

    file_bytes = await resume.read(MAX_FILE_SIZE + 1)
    await resume.close()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded resume is empty.",
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Resume must be smaller than 5 MB.",
        )

    try:
        # 1. Extract resume text
        resume_text = extract_resume_text(
            resume.filename,
            file_bytes,
        )

        # 2. Extract structured resume and JD information
        parsed_resume, parsed_jd = extract_resume_and_jd(
            resume_text,
            job_description,
        )

        # 3. Calculate semantic similarity
        semantic_score = compute_semantic_similarity(
            resume_text,
            job_description,
        )

        # 4. Match technical skills
        skills_found, missing_skills, skill_score = match_skills(
            parsed_resume.skills,
            parsed_jd.required_skills,
        )

        # 5. Calculate overall match score
        if parsed_jd.required_skills:
            overall_score = round(
                (skill_score * 0.60)
                + (semantic_score * 0.40),
                2,
            )
        else:
            overall_score = semantic_score

        # 6. Generate AI career feedback
        feedback = generate_agent_feedback(
            parsed_resume,
            parsed_jd,
            skills_found,
            missing_skills,
            overall_score,
        )

        # 7. Prepare final result
        result = AnalysisResult(
            job_title=parsed_jd.job_title,
            candidate_name=parsed_resume.candidate_name,
            overall_match_score=overall_score,
            semantic_similarity_score=semantic_score,
            skill_match_score=skill_score,
            skills_found=skills_found,
            missing_skills=missing_skills,
            relevant_experience=feedback.relevant_experience,
            education=parsed_resume.education,
            projects=parsed_resume.projects,
            suggested_improvements=feedback.suggested_improvements,
            interview_questions=feedback.interview_questions,
            summary_verdict=feedback.summary_verdict,
        )

        # 8. Save result in SQLite database
        record_id = save_analysis(result.model_dump())

        result.record_id = record_id

        logger.info(
            "Analysis completed successfully. Record ID: %s",
            record_id,
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        logger.exception("Resume analysis failed.")

        raise HTTPException(
            status_code=502,
            detail="Resume analysis failed. Check server logs and API configuration.",
        ) from error
