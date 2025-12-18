"""
Questions routes
CRUD operations for questions
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Test, Question, AnswerOption
from schemas import (
    QuestionCreate,
    QuestionUpdate,
    QuestionResponse,
)
from security import get_admin_user

router = APIRouter()


@router.post("/", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
async def create_question(
    question_data: QuestionCreate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new question (Admin only)
    """
    # Check if test exists
    result = await db.execute(select(Test).where(Test.id == question_data.test_id))
    test = result.scalar_one_or_none()
    
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )
    
    # Create question
    new_question = Question(
        test_id=question_data.test_id,
        question_text=question_data.question_text,
        question_type=question_data.question_type,
        points=question_data.points,
        image_url=question_data.image_url,
        correct_answer=question_data.correct_answer,
        order_index=question_data.order_index,
    )
    
    db.add(new_question)
    await db.flush()  # Get question ID
    
    # Create answer options if provided (for MCQ)
    if question_data.answer_options:
        for option_data in question_data.answer_options:
            answer_option = AnswerOption(
                question_id=new_question.id,
                option_text=option_data.option_text,
                is_correct=option_data.is_correct,
                order_index=option_data.order_index,
            )
            db.add(answer_option)
    
    # Update test total_points
    test.total_points += question_data.points
    
    await db.commit()
    await db.refresh(new_question)
    
    # Load answer_options relationship
    result = await db.execute(
        select(Question)
        .options(selectinload(Question.answer_options))
        .where(Question.id == new_question.id)
    )
    question_with_options = result.scalar_one()
    
    return QuestionResponse.model_validate(question_with_options)


@router.get("/", response_model=List[QuestionResponse])
async def get_questions(
    test_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all questions for a test (Admin only)
    """
    result = await db.execute(
        select(Question)
        .options(selectinload(Question.answer_options))
        .where(Question.test_id == test_id)
        .order_by(Question.order_index)
    )
    questions = result.scalars().all()
    
    return [QuestionResponse.model_validate(q) for q in questions]


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get question by ID (Admin only)
    """
    result = await db.execute(
        select(Question)
        .options(selectinload(Question.answer_options))
        .where(Question.id == question_id)
    )
    question = result.scalar_one_or_none()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    return QuestionResponse.model_validate(question)


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: UUID,
    question_data: QuestionUpdate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update question (Admin only)
    """
    result = await db.execute(
        select(Question)
        .options(selectinload(Question.answer_options))
        .where(Question.id == question_id)
    )
    question = result.scalar_one_or_none()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    # Track points change for test total
    old_points = question.points
    
    # Update question fields
    update_data = question_data.model_dump(exclude_unset=True, exclude={'answer_options'})
    for field, value in update_data.items():
        setattr(question, field, value)
    
    # Update answer options if provided
    if question_data.answer_options is not None:
        # Delete old options
        await db.execute(
            select(AnswerOption).where(AnswerOption.question_id == question_id)
        )
        for option in question.answer_options:
            await db.delete(option)
        
        # Create new options
        for option_data in question_data.answer_options:
            answer_option = AnswerOption(
                question_id=question.id,
                option_text=option_data.option_text,
                is_correct=option_data.is_correct,
                order_index=option_data.order_index,
            )
            db.add(answer_option)
    
    # Update test total_points if points changed
    if question_data.points is not None and question_data.points != old_points:
        test = await db.get(Test, question.test_id)
        test.total_points = test.total_points - old_points + question_data.points
    
    await db.commit()
    await db.refresh(question)
    
    # Reload with options
    result = await db.execute(
        select(Question)
        .options(selectinload(Question.answer_options))
        .where(Question.id == question_id)
    )
    updated_question = result.scalar_one()
    
    return QuestionResponse.model_validate(updated_question)


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete question (Admin only)
    """
    result = await db.execute(select(Question).where(Question.id == question_id))
    question = result.scalar_one_or_none()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    # Update test total_points
    test = await db.get(Test, question.test_id)
    test.total_points -= question.points
    
    await db.delete(question)
    await db.commit()
    
    return None
