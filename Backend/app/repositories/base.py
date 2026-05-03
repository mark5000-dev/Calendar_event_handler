"""
Base repository class with common CRUD operations.
"""
from typing import Generic, Optional, Type, TypeVar
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations."""

    def __init__(self, session: AsyncSession, model: Type[T]):
        """
        Initialize repository.
        
        Args:
            session: AsyncSession for database operations
            model: SQLAlchemy model class
        """
        self.session = session
        self.model = model

    async def create(self, **kwargs) -> T:
        """
        Create and save a new record.
        
        Args:
            **kwargs: Model field values
            
        Returns:
            Created model instance
        """
        if "id" not in kwargs:
            kwargs["id"] = str(uuid4())
        
        db_obj = self.model(**kwargs)
        self.session.add(db_obj)
        await self.session.flush()
        return db_obj

    async def get_by_id(self, id: str) -> Optional[T]:
        """
        Get record by ID.
        
        Args:
            id: Record ID
            
        Returns:
            Model instance or None
        """
        return await self.session.get(self.model, id)

    async def get_by_field(self, field_name: str, value: str) -> Optional[T]:
        """
        Get record by any field.
        
        Args:
            field_name: Field name
            value: Field value
            
        Returns:
            Model instance or None
        """
        field = getattr(self.model, field_name)
        stmt = select(self.model).where(field == value)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def list_all(self) -> list[T]:
        """
        Get all records.
        
        Returns:
            List of model instances
        """
        stmt = select(self.model)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update(self, id: str, **kwargs) -> Optional[T]:
        """
        Update a record.
        
        Args:
            id: Record ID
            **kwargs: Fields to update
            
        Returns:
            Updated model instance or None
        """
        db_obj = await self.get_by_id(id)
        if not db_obj:
            return None
        
        for field, value in kwargs.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        
        await self.session.flush()
        return db_obj

    async def delete(self, id: str) -> bool:
        """
        Delete a record.
        
        Args:
            id: Record ID
            
        Returns:
            True if deleted, False if not found
        """
        db_obj = await self.get_by_id(id)
        if not db_obj:
            return False
        
        await self.session.delete(db_obj)
        await self.session.flush()
        return True

    async def commit(self) -> None:
        """Commit transaction."""
        await self.session.commit()

    async def rollback(self) -> None:
        """Rollback transaction."""
        await self.session.rollback()
