"""
Authentication routes.
Handles user registration and login.
"""
from datetime import timedelta
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import hash_password, create_access_token, verify_password
from app.models import User
from app.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from app.notifications.email_service import EmailService

router = APIRouter()
email_service = EmailService()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Register a new user.
    
    Args:
        user_data: User registration data
        db: Database session
        
    Returns:
        Created user
        
    Raises:
        HTTPException: If email or username already exists
    """
    # Check if user already exists
    stmt = (
        "SELECT * FROM users WHERE email = :email OR username = :username"
    )
    # Use raw SQL for simplicity in this example
    
    existing_user = await db.execute(
        f"SELECT id FROM users WHERE email = '{user_data.email}' OR username = '{user_data.username}'"
    )
    
    if existing_user.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        )
    
    # Create new user
    new_user = User(
        id=str(uuid4()),
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Send welcome email (fire and forget)
    await email_service.send_welcome_email(
        to_email=user_data.email,
        username=user_data.username,
    )
    
    return new_user


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    User login endpoint.
    
    Args:
        credentials: User email and password
        db: Database session
        
    Returns:
        Access token
        
    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by email
    user = await db.execute(
        f"SELECT * FROM users WHERE email = '{credentials.email}'"
    )
    user_obj = user.scalars().first()
    
    if not user_obj or not verify_password(
        credentials.password,
        user_obj.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    if not user_obj.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user_obj.id},
        expires_delta=timedelta(days=30),
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
