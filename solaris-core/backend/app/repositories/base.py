"""Base repository with common CRUD operations."""

from typing import Any, Generic, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Base repository providing common database operations.
    
    This class implements the Repository pattern for clean data access.
    
    Type Parameters:
        ModelType: The SQLAlchemy model type this repository handles.
    """

    def __init__(self, session: AsyncSession, model: type[ModelType]) -> None:
        """Initialize repository.
        
        Args:
            session: Database session.
            model: SQLAlchemy model class.
        """
        self._session = session
        self._model = model

    async def get_by_id(self, id_: Any) -> ModelType | None:
        """Get entity by primary key.
        
        Args:
            id_: Primary key value.
            
        Returns:
            Model instance or None if not found.
        """
        result = await self._session.execute(
            select(self._model).where(self._model.id == id_)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ModelType]:
        """Get all entities with pagination.
        
        Args:
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of model instances.
        """
        result = await self._session.execute(
            select(self._model)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, obj_in: dict[str, Any]) -> ModelType:
        """Create new entity.
        
        Args:
            obj_in: Dictionary of field values.
            
        Returns:
            Created model instance.
        """
        db_obj = self._model(**obj_in)
        self._session.add(db_obj)
        await self._session.flush()
        await self._session.refresh(db_obj)
        return db_obj

    async def create_many(self, objs_in: list[dict[str, Any]]) -> list[ModelType]:
        """Create multiple entities.
        
        Args:
            objs_in: List of dictionaries with field values.
            
        Returns:
            List of created model instances.
        """
        db_objs = [self._model(**obj_in) for obj_in in objs_in]
        self._session.add_all(db_objs)
        await self._session.flush()
        for db_obj in db_objs:
            await self._session.refresh(db_obj)
        return db_objs

    async def update(
        self,
        db_obj: ModelType,
        obj_in: dict[str, Any],
    ) -> ModelType:
        """Update existing entity.
        
        Args:
            db_obj: Existing model instance.
            obj_in: Dictionary of updated field values.
            
        Returns:
            Updated model instance.
        """
        for field, value in obj_in.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        
        self._session.add(db_obj)
        await self._session.flush()
        await self._session.refresh(db_obj)
        return db_obj

    async def delete(self, db_obj: ModelType) -> None:
        """Delete entity.
        
        Args:
            db_obj: Model instance to delete.
        """
        await self._session.delete(db_obj)
        await self._session.flush()

    async def count(self) -> int:
        """Get total count of entities.
        
        Returns:
            Total number of records.
        """
        result = await self._session.execute(
            select(func.count()).select_from(self._model)
        )
        return result.scalar_one()

    async def exists(self, id_: Any) -> bool:
        """Check if entity exists by ID.
        
        Args:
            id_: Primary key value.
            
        Returns:
            True if entity exists, False otherwise.
        """
        result = await self._session.execute(
            select(func.count())
            .select_from(self._model)
            .where(self._model.id == id_)
        )
        return result.scalar_one() > 0

    def _apply_filters(
        self,
        query: Select[tuple[ModelType]],
        filters: dict[str, Any],
    ) -> Select[tuple[ModelType]]:
        """Apply filters to query.
        
        Args:
            query: Base query.
            filters: Dictionary of field-value pairs to filter by.
            
        Returns:
            Filtered query.
        """
        for field, value in filters.items():
            if hasattr(self._model, field) and value is not None:
                query = query.where(getattr(self._model, field) == value)
        return query
