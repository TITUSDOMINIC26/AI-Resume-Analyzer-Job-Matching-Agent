
from typing import List, Optional
from pydantic import BaseModel, Field


class ParsedResume(BaseModel):
    candidate_name: str = Field(default="Unknown")
    skills: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    experience_summary: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)


class ParsedJD(BaseModel):
    job_title: str = Field(default="Target Role")
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)


class InterviewQuestion(BaseModel):
    skill: str
    question: str
    focus_tip: str


class AnalysisResult(BaseModel):
    job_title: str
    candidate_name: str

    overall_match_score: float
    semantic_similarity_score: float
    skill_match_score: float

    skills_found: List[str]
    missing_skills: List[str]

    relevant_experience: List[str]
    education: List[str]
    projects: List[str]

    suggested_improvements: List[str]
    interview_questions: List[InterviewQuestion]

    summary_verdict: str

    record_id: Optional[int] = None
