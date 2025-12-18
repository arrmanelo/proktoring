"""
Tests routes
CRUD operations for tests
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Test, Question
from schemas import (
    TestCreate, 
    TestUpdate, 
    TestResponse, 
    TestWithQuestionsResponse
)
from security import get_current_user, get_admin_user

router = APIRouter()


@router.post("/", response_model=TestResponse, status_code=status.HTTP_201_CREATED)
async def create_test(
    test_data: TestCreate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new test (Admin only)
    """
    new_test = Test(
        **test_data.model_dump(),
        created_by=current_user.id,
    )
    
    db.add(new_test)
    await db.commit()
    await db.refresh(new_test)
    
    return TestResponse.model_validate(new_test)


@router.get("/", response_model=List[TestResponse])
async def get_tests(
    skip: int = 0,
    limit: int = 100,
    published_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of tests
    Students see only published tests
    Admins see all tests
    """
    query = select(Test)
    
    # Students can only see published tests
    if current_user.role == "student" or published_only:
        query = query.where(Test.is_published == True)
    
    query = query.offset(skip).limit(limit).order_by(Test.created_at.desc())
    
    result = await db.execute(query)
    tests = result.scalars().all()
    
    return [TestResponse.model_validate(test) for test in tests]


@router.get("/{test_id}", response_model=TestWithQuestionsResponse)
async def get_test(
    test_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get test by ID with questions
    """
    result = await db.execute(
        select(Test)
        .options(selectinload(Test.questions).selectinload(Question.answer_options))
        .where(Test.id == test_id)
    )
    test = result.scalar_one_or_none()
    
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )
    
    # Students can only see published tests
    if current_user.role == "student" and not test.is_published:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Test is not published yet"
        )
    
    return TestWithQuestionsResponse.model_validate(test)


@router.put("/{test_id}", response_model=TestResponse)
async def update_test(
    test_id: UUID,
    test_data: TestUpdate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update test (Admin only)
    """
    result = await db.execute(select(Test).where(Test.id == test_id))
    test = result.scalar_one_or_none()
    
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )
    
    # Update fields
    update_data = test_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(test, field, value)
    
    await db.commit()
    await db.refresh(test)
    
    return TestResponse.model_validate(test)


@router.delete("/{test_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test(
    test_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete test (Admin only)
    """
    result = await db.execute(select(Test).where(Test.id == test_id))
    test = result.scalar_one_or_none()
    
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )
    
    await db.delete(test)
    await db.commit()
    
    return None
