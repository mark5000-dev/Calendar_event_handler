"""
Meal planning routes.
"""
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User, MealPlan
from app.schemas import MealPlanCreate, MealPlanResponse, MealPlanUpdate
from app.api.dependencies import get_current_user

router = APIRouter()


@router.post("", response_model=MealPlanResponse, status_code=status.HTTP_201_CREATED)
async def create_meal_plan(
    meal_data: MealPlanCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MealPlan:
    """
    Create a new meal plan entry.
    
    Args:
        meal_data: Meal plan creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created meal plan entry
    """
    new_meal = MealPlan(
        id=str(uuid4()),
        user_id=current_user.id,
        meal_date=meal_data.meal_date,
        meal_type=meal_data.meal_type,
        meal_name=meal_data.meal_name,
        description=meal_data.description,
        ingredients=meal_data.ingredients,
        notes=meal_data.notes,
    )
    
    db.add(new_meal)
    await db.commit()
    await db.refresh(new_meal)
    
    return new_meal


@router.get("", response_model=list[MealPlanResponse])
async def list_meal_plans(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[MealPlan]:
    """
    List all meal plans for current user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of meal plans
    """
    user = await db.get(User, current_user.id)
    return user.meal_plans if user else []


@router.get("/{meal_id}", response_model=MealPlanResponse)
async def get_meal_plan(
    meal_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MealPlan:
    """
    Get a specific meal plan entry.
    
    Args:
        meal_id: Meal plan ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Meal plan details
        
    Raises:
        HTTPException: If meal plan not found or not authorized
    """
    meal = await db.get(MealPlan, meal_id)
    
    if not meal or meal.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal plan not found",
        )
    
    return meal


@router.put("/{meal_id}", response_model=MealPlanResponse)
async def update_meal_plan(
    meal_id: str,
    meal_data: MealPlanUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MealPlan:
    """
    Update a meal plan entry.
    
    Args:
        meal_id: Meal plan ID
        meal_data: Updated meal plan data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated meal plan
        
    Raises:
        HTTPException: If meal plan not found or not authorized
    """
    meal = await db.get(MealPlan, meal_id)
    
    if not meal or meal.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal plan not found",
        )
    
    # Update only provided fields
    update_data = meal_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(meal, field, value)
    
    meal.updated_at = datetime.now(timezone.utc)
    
    await db.commit()
    await db.refresh(meal)
    
    return meal


@router.delete("/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meal_plan(
    meal_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a meal plan entry.
    
    Args:
        meal_id: Meal plan ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If meal plan not found or not authorized
    """
    meal = await db.get(MealPlan, meal_id)
    
    if not meal or meal.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal plan not found",
        )
    
    await db.delete(meal)
    await db.commit()
