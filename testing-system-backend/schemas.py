"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from models import UserRole, QuestionType, SessionStatus, RecordType


# ========================
# User Schemas
# ========================

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2)
    role: UserRole = UserRole.STUDENT


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


# ========================
# Test Schemas
# ========================

class TestBase(BaseModel):
    title: str = Field(min_length=3, max_length=500)
    description: Optional[str] = None
    duration_minutes: int = Field(gt=0, le=300)
    passing_score: int = Field(ge=0, le=100)


class TestCreate(TestBase):
    pass


class TestUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=500)
    description: Optional[str] = None
    duration_minutes: Optional[int] = Field(None, gt=0, le=300)
    passing_score: Optional[int] = Field(None, ge=0, le=100)
    is_published: Optional[bool] = None


class TestResponse(TestBase):
    id: UUID
    created_by: UUID
    total_points: int
    is_published: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TestWithQuestionsResponse(TestResponse):
    questions: List["QuestionResponse"] = []


# ========================
# Question Schemas
# ========================

class AnswerOptionCreate(BaseModel):
    option_text: str
    is_correct: bool
    order_index: int


class AnswerOptionResponse(BaseModel):
    id: UUID
    option_text: str
    is_correct: bool
    order_index: int
    
    model_config = ConfigDict(from_attributes=True)


class AnswerOptionResponseStudent(BaseModel):
    """Answer options without is_correct field (for students)"""
    id: UUID
    option_text: str
    order_index: int
    
    model_config = ConfigDict(from_attributes=True)


class QuestionBase(BaseModel):
    question_text: str
    question_type: QuestionType
    points: int = Field(default=1, ge=1)
    image_url: Optional[str] = None
    order_index: int


class QuestionCreate(QuestionBase):
    test_id: UUID
    correct_answer: Optional[dict] = None  # For text/number questions
    answer_options: Optional[List[AnswerOptionCreate]] = None  # For MCQ


class QuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    question_type: Optional[QuestionType] = None
    points: Optional[int] = Field(None, ge=1)
    image_url: Optional[str] = None
    order_index: Optional[int] = None
    correct_answer: Optional[dict] = None
    answer_options: Optional[List[AnswerOptionCreate]] = None


class QuestionResponse(QuestionBase):
    id: UUID
    test_id: UUID
    correct_answer: Optional[dict] = None
    created_at: datetime
    answer_options: List[AnswerOptionResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


class QuestionResponseStudent(BaseModel):
    """Question response for students (without correct answers)"""
    id: UUID
    test_id: UUID
    question_text: str
    question_type: QuestionType
    points: int
    image_url: Optional[str] = None
    order_index: int
    answer_options: List[AnswerOptionResponseStudent] = []
    
    model_config = ConfigDict(from_attributes=True)


# ========================
# Test Session Schemas
# ========================

class TestSessionStart(BaseModel):
    test_id: UUID


class TestSessionResponse(BaseModel):
    id: UUID
    test_id: UUID
    student_id: UUID
    started_at: datetime
    completed_at: Optional[datetime] = None
    score: Optional[int] = None
    status: SessionStatus
    ip_address: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class TestSessionWithTest(TestSessionResponse):
    test: TestResponse


# ========================
# Student Answer Schemas
# ========================

class StudentAnswerCreate(BaseModel):
    question_id: UUID
    answer_text: Optional[str] = None  # For text/number answers
    answer_data: Optional[dict] = None  # For MCQ: {"selected_option_ids": ["uuid1", "uuid2"]}


class StudentAnswerResponse(BaseModel):
    id: UUID
    session_id: UUID
    question_id: UUID
    answer_text: Optional[str] = None
    answer_data: Optional[dict] = None
    is_correct: Optional[bool] = None
    points_earned: Optional[int] = None
    answered_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class StudentAnswerWithQuestion(StudentAnswerResponse):
    question: QuestionResponse


# ========================
# Proctoring Schemas
# ========================

class ProctoringRecordCreate(BaseModel):
    session_id: UUID
    video_url: str
    record_type: RecordType = RecordType.CAMERA
    file_size: Optional[int] = None
    duration_seconds: Optional[int] = None
    metadata: Optional[dict] = None


class ProctoringRecordResponse(BaseModel):
    id: UUID
    session_id: UUID
    video_url: str
    record_type: RecordType
    file_size: Optional[int] = None
    duration_seconds: Optional[int] = None
    metadata: Optional[dict] = None
    created_at: datetime
    expires_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


# ========================
# Results Schemas
# ========================

class TestResultResponse(BaseModel):
    session: TestSessionResponse
    test: TestResponse
    answers: List[StudentAnswerWithQuestion]
    total_questions: int
    answered_questions: int
    correct_answers: int
    score_percentage: float


class TestStatistics(BaseModel):
    test_id: UUID
    test_title: str
    total_sessions: int
    completed_sessions: int
    average_score: float
    passing_rate: float
    max_score: int
    min_score: int


# ========================
# File Upload Schemas
# ========================

class FileUploadResponse(BaseModel):
    url: str
    filename: str
    size: int
    content_type: str


# ========================
# Error Response
# ========================

class ErrorResponse(BaseModel):
    detail: str
    code: Optional[str] = None
