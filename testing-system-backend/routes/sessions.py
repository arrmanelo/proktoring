"""
Test Sessions routes
Start, complete, and manage test sessions
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import get_db
from models import (
    User, Test, Question, TestSession, StudentAnswer,
    SessionStatus, QuestionType, AnswerOption
)
from schemas import (
    TestSessionStart, TestSessionResponse,
    StudentAnswerCreate, StudentAnswerResponse,
    TestWithQuestionsResponse, QuestionResponseStudent,
    AnswerOptionResponseStudent
)
from security import get_current_user


router = APIRouter()


# ========================
# Helper Functions
# ========================

async def calculate_session_score(session_id: UUID, db: AsyncSession) -> int:
    """
    Calculate the total score for a test session.
    Auto-checks MCQ answers and marks them as correct/incorrect.
    Text/number answers are left for manual review.

    Returns the total points earned.
    """
    # Get session with all answers and questions
    result = await db.execute(
        select(TestSession)
        .options(selectinload(TestSession.student_answers))
        .where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    total_points = 0

    # Process each answer
    for answer in session.student_answers:
        # Get the question with answer options
        question_result = await db.execute(
            select(Question)
            .options(selectinload(Question.answer_options))
            .where(Question.id == answer.question_id)
        )
        question = question_result.scalar_one_or_none()

        if not question:
            continue

        # Check based on question type
        if question.question_type == QuestionType.SINGLE_CHOICE:
            # Single choice: check if selected option is correct
            if answer.answer_data and "selected_option_ids" in answer.answer_data:
                selected_ids = answer.answer_data["selected_option_ids"]
                if len(selected_ids) == 1:
                    # Find the selected option
                    for option in question.answer_options:
                        if str(option.id) in selected_ids:
                            answer.is_correct = option.is_correct
                            answer.points_earned = question.points if option.is_correct else 0
                            break
                else:
                    answer.is_correct = False
                    answer.points_earned = 0
            else:
                answer.is_correct = False
                answer.points_earned = 0

        elif question.question_type == QuestionType.MULTIPLE_CHOICE:
            # Multiple choice: all selected must be correct and all correct must be selected
            if answer.answer_data and "selected_option_ids" in answer.answer_data:
                selected_ids = set(answer.answer_data["selected_option_ids"])
                correct_ids = set(str(opt.id) for opt in question.answer_options if opt.is_correct)

                # Check if sets match exactly
                answer.is_correct = (selected_ids == correct_ids)
                answer.points_earned = question.points if answer.is_correct else 0
            else:
                answer.is_correct = False
                answer.points_earned = 0

        elif question.question_type == QuestionType.NUMBER_ANSWER:
            # Number answer: compare with tolerance if specified
            if answer.answer_text and question.correct_answer:
                try:
                    student_answer = float(answer.answer_text)
                    correct_value = float(question.correct_answer.get("value", 0))
                    tolerance = float(question.correct_answer.get("tolerance", 0))

                    if abs(student_answer - correct_value) <= tolerance:
                        answer.is_correct = True
                        answer.points_earned = question.points
                    else:
                        answer.is_correct = False
                        answer.points_earned = 0
                except (ValueError, TypeError):
                    answer.is_correct = False
                    answer.points_earned = 0
            else:
                answer.is_correct = False
                answer.points_earned = 0

        elif question.question_type == QuestionType.TEXT_ANSWER:
            # Text answer: leave for manual review
            answer.is_correct = None
            answer.points_earned = None

        # Add to total if points earned (skip None values)
        if answer.points_earned is not None:
            total_points += answer.points_earned

    # Update session score
    session.score = total_points
    await db.commit()

    return total_points


# ========================
# Endpoints
# ========================

@router.post("/start", response_model=TestSessionResponse, status_code=status.HTTP_201_CREATED)
async def start_test_session(
    session_data: TestSessionStart,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Start a new test session.
    - Checks that test is published
    - Creates TestSession with status=in_progress
    - Returns session_id and test details (without correct answers)
    """
    # Get test with questions
    result = await db.execute(
        select(Test)
        .options(selectinload(Test.questions).selectinload(Question.answer_options))
        .where(Test.id == session_data.test_id)
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    if not test.is_published:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test is not published yet"
        )

    # Get client IP
    client_ip = request.client.host if request.client else None

    # Create new session
    new_session = TestSession(
        test_id=test.id,
        student_id=current_user.id,
        status=SessionStatus.IN_PROGRESS,
        ip_address=client_ip,
        meta={"user_agent": request.headers.get("user-agent")}
    )

    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    return TestSessionResponse.model_validate(new_session)


@router.get("/{session_id}/test", response_model=TestWithQuestionsResponse)
async def get_session_test(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get test details for a session (without correct answers for students).
    Only the session owner can access.
    """
    # Get session
    result = await db.execute(
        select(TestSession)
        .where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    # Check access rights
    if session.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this session"
        )

    # Get test with questions
    test_result = await db.execute(
        select(Test)
        .options(selectinload(Test.questions).selectinload(Question.answer_options))
        .where(Test.id == session.test_id)
    )
    test = test_result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Convert to response model (removes correct_answer field for students)
    test_dict = {
        "id": test.id,
        "created_by": test.created_by,
        "title": test.title,
        "description": test.description,
        "duration_minutes": test.duration_minutes,
        "passing_score": test.passing_score,
        "total_points": test.total_points,
        "is_published": test.is_published,
        "created_at": test.created_at,
        "updated_at": test.updated_at,
        "questions": [
            {
                "id": q.id,
                "test_id": q.test_id,
                "question_text": q.question_text,
                "question_type": q.question_type,
                "points": q.points,
                "image_url": q.image_url,
                "order_index": q.order_index,
                "answer_options": [
                    {
                        "id": opt.id,
                        "option_text": opt.option_text,
                        "order_index": opt.order_index
                    }
                    for opt in sorted(q.answer_options, key=lambda x: x.order_index)
                ]
            }
            for q in sorted(test.questions, key=lambda x: x.order_index)
        ]
    }

    return TestWithQuestionsResponse.model_validate(test_dict)


@router.post("/{session_id}/answer", response_model=StudentAnswerResponse)
async def save_answer(
    session_id: UUID,
    answer_data: StudentAnswerCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Save or update student's answer to a question.
    Supports auto-save (upsert logic).
    - Checks that session is in_progress
    - Checks that user owns the session
    - Creates or updates StudentAnswer
    """
    # Get session
    result = await db.execute(
        select(TestSession).where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    # Check access rights
    if session.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this session"
        )

    # Check session status
    if session.status != SessionStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot save answer: session is {session.status}"
        )

    # Verify question belongs to the test
    question_result = await db.execute(
        select(Question).where(
            Question.id == answer_data.question_id,
            Question.test_id == session.test_id
        )
    )
    question = question_result.scalar_one_or_none()

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found or doesn't belong to this test"
        )

    # Check if answer already exists (for upsert)
    existing_answer_result = await db.execute(
        select(StudentAnswer).where(
            StudentAnswer.session_id == session_id,
            StudentAnswer.question_id == answer_data.question_id
        )
    )
    existing_answer = existing_answer_result.scalar_one_or_none()

    if existing_answer:
        # Update existing answer
        existing_answer.answer_text = answer_data.answer_text
        existing_answer.answer_data = answer_data.answer_data
        existing_answer.answered_at = datetime.utcnow()
        # Reset correctness (will be recalculated on completion)
        existing_answer.is_correct = None
        existing_answer.points_earned = None

        await db.commit()
        await db.refresh(existing_answer)

        return StudentAnswerResponse.model_validate(existing_answer)
    else:
        # Create new answer
        new_answer = StudentAnswer(
            session_id=session_id,
            question_id=answer_data.question_id,
            answer_text=answer_data.answer_text,
            answer_data=answer_data.answer_data
        )

        db.add(new_answer)
        await db.commit()
        await db.refresh(new_answer)

        return StudentAnswerResponse.model_validate(new_answer)


@router.post("/{session_id}/complete", response_model=TestSessionResponse)
async def complete_test_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Complete a test session.
    - Sets status=completed and completed_at
    - Runs auto-check for MCQ questions
    - Calculates total score
    - Returns results
    """
    # Get session
    result = await db.execute(
        select(TestSession).where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    # Check access rights
    if session.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this session"
        )

    # Check session status
    if session.status != SessionStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Session is already {session.status}"
        )

    # Update session status
    session.status = SessionStatus.COMPLETED
    session.completed_at = datetime.utcnow()

    await db.commit()

    # Calculate score (auto-check MCQ)
    total_score = await calculate_session_score(session_id, db)

    # Refresh to get updated data
    await db.refresh(session)

    return TestSessionResponse.model_validate(session)


@router.get("/{session_id}", response_model=TestSessionResponse)
async def get_session_details(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get session details including status and score.
    Only the session owner can access.
    """
    # Get session
    result = await db.execute(
        select(TestSession).where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    # Check access rights
    if session.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this session"
        )

    return TestSessionResponse.model_validate(session)


@router.get("/{session_id}/answers", response_model=list[StudentAnswerResponse])
async def get_session_answers(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all answers for a session.
    Only the session owner can access.
    """
    # Get session
    result = await db.execute(
        select(TestSession).where(TestSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    # Check access rights
    if session.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this session"
        )

    # Get all answers
    answers_result = await db.execute(
        select(StudentAnswer)
        .where(StudentAnswer.session_id == session_id)
        .order_by(StudentAnswer.answered_at)
    )
    answers = answers_result.scalars().all()

    return [StudentAnswerResponse.model_validate(answer) for answer in answers]
