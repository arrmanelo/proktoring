"""
Database models for Testing System with Proctoring
SQLAlchemy 2.0 with async support
"""
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean, Integer, String, Text, DateTime, Enum, 
    ForeignKey, BigInteger, JSON, Index
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


# Enums
class UserRole(str, PyEnum):
    STUDENT = "student"
    ADMIN = "admin"
    ORGANIZER = "organizer"
    SUPERUSER = "superuser"


class QuestionType(str, PyEnum):
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    TEXT_ANSWER = "text_answer"
    NUMBER_ANSWER = "number_answer"


class SessionStatus(str, PyEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    EXPIRED = "expired"


class RecordType(str, PyEnum):
    CAMERA = "camera"
    SCREEN = "screen"
    AUDIO = "audio"


# Base
class Base(DeclarativeBase):
    pass


# Models
class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.STUDENT, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    created_tests: Mapped[list["Test"]] = relationship("Test", back_populates="creator", foreign_keys="Test.created_by")
    test_sessions: Mapped[list["TestSession"]] = relationship("TestSession", back_populates="student")

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Test(Base):
    __tablename__ = "tests"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    passing_score: Mapped[int] = mapped_column(Integer, nullable=False)
    total_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    creator: Mapped["User"] = relationship("User", back_populates="created_tests", foreign_keys=[created_by])
    questions: Mapped[list["Question"]] = relationship("Question", back_populates="test", cascade="all, delete-orphan")
    test_sessions: Mapped[list["TestSession"]] = relationship("TestSession", back_populates="test")

    __table_args__ = (
        Index("idx_test_created_by", "created_by"),
        Index("idx_test_is_published", "is_published"),
    )

    def __repr__(self):
        return f"<Test {self.title}>"


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    test_id: Mapped[UUID] = mapped_column(ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[QuestionType] = mapped_column(Enum(QuestionType), nullable=False)
    points: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    correct_answer: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # For validation
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    test: Mapped["Test"] = relationship("Test", back_populates="questions")
    answer_options: Mapped[list["AnswerOption"]] = relationship("AnswerOption", back_populates="question", cascade="all, delete-orphan")
    student_answers: Mapped[list["StudentAnswer"]] = relationship("StudentAnswer", back_populates="question")

    __table_args__ = (
        Index("idx_question_test_id", "test_id"),
        Index("idx_question_order", "test_id", "order_index"),
    )

    def __repr__(self):
        return f"<Question {self.question_type} - {self.points}pts>"


class AnswerOption(Base):
    __tablename__ = "answer_options"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    option_text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    question: Mapped["Question"] = relationship("Question", back_populates="answer_options")

    __table_args__ = (
        Index("idx_answer_option_question_id", "question_id"),
    )

    def __repr__(self):
        return f"<AnswerOption {'✓' if self.is_correct else '✗'}>"


class TestSession(Base):
    __tablename__ = "test_sessions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    test_id: Mapped[UUID] = mapped_column(ForeignKey("tests.id"), nullable=False)
    student_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[SessionStatus] = mapped_column(Enum(SessionStatus), default=SessionStatus.IN_PROGRESS, nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)  # IPv6 support
    meta: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    test: Mapped["Test"] = relationship("Test", back_populates="test_sessions")
    student: Mapped["User"] = relationship("User", back_populates="test_sessions")
    student_answers: Mapped[list["StudentAnswer"]] = relationship("StudentAnswer", back_populates="session", cascade="all, delete-orphan")
    proctoring_records: Mapped[list["ProctoringRecord"]] = relationship("ProctoringRecord", back_populates="session", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_session_student_id", "student_id"),
        Index("idx_session_test_id", "test_id"),
        Index("idx_session_status", "status"),
    )

    def __repr__(self):
        return f"<TestSession {self.status}>"


class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(ForeignKey("test_sessions.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id"), nullable=False)
    answer_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    answer_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # For multiple choice
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    points_earned: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    answered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    session: Mapped["TestSession"] = relationship("TestSession", back_populates="student_answers")
    question: Mapped["Question"] = relationship("Question", back_populates="student_answers")

    __table_args__ = (
        Index("idx_student_answer_session_id", "session_id"),
        Index("idx_student_answer_question_id", "question_id"),
    )

    def __repr__(self):
        return f"<StudentAnswer {'✓' if self.is_correct else '✗' if self.is_correct is not None else '?'}>"


class ProctoringRecord(Base):
    __tablename__ = "proctoring_records"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(ForeignKey("test_sessions.id", ondelete="CASCADE"), nullable=False)
    video_url: Mapped[str] = mapped_column(String(500), nullable=False)
    record_type: Mapped[RecordType] = mapped_column(Enum(RecordType), default=RecordType.CAMERA, nullable=False)
    file_size: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    meta: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # IP, browser, timestamp
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    session: Mapped["TestSession"] = relationship("TestSession", back_populates="proctoring_records")

    __table_args__ = (
        Index("idx_proctoring_session_id", "session_id"),
        Index("idx_proctoring_expires_at", "expires_at"),
    )

    def __repr__(self):
        return f"<ProctoringRecord {self.record_type}>"
