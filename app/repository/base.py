from typing import List

from sqlalchemy import select, insert, delete, func, update, distinct

from app.database import async_session_maker
from app.exceptions import RecordNotFoundException
from sqlalchemy.orm import DeclarativeBase, joinedload


# This is my own ORM that uses sqlalchemy orm inside. I made this for convenient interaction with the DB.

class BaseRepository:
    @classmethod
    def build_joinedload(cls, joinedload_field: str):
        parts = joinedload_field.split('.')
        option = joinedload(getattr(cls, parts[0]))
        current_class = cls
        for i in range(len(parts)-1):
            current_class = getattr(current_class, parts[i]).property.mapper.class_
            option = option.joinedload(getattr(current_class, parts[i+1]))
        return option

    @classmethod
    def build_joined(cls, query, join_fields: List):

        for join_field in join_fields:
            parts = join_field.split('.')

            current_class = cls
            for part in parts:
                query = query.join(getattr(current_class, part))
                current_class = getattr(current_class, part).property.mapper.class_

        return query

    @classmethod
    async def get_all(cls, filter=None, order_by: List = None, joinedload_with: List[str] = None,
                      join_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls)
            if join_with:
                query = cls.build_joined(query, join_with)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            if filter is not None:
                query = query.filter(filter)
            if order_by is not None:
                query = query.order_by(*order_by)

            result = await session.execute(query)
            return result.unique().scalars().all()

    @classmethod
    async def paginate(cls, page: int, limit: int, filter=None, order_by: List = None,
                       joinedload_with: List[str] = None, join_with: List[str] = None):
        async with async_session_maker() as session:

            subquery = (
                select(cls).distinct()
                .limit(limit).offset((page - 1) * limit)
            )
            if filter is not None:
                subquery = subquery.filter(filter)
            if order_by:
                subquery = subquery.order_by(*order_by)
            if join_with:
                subquery = cls.build_joined(subquery, join_with)

            subquery = subquery.subquery()

            query = select(cls).join(subquery, cls.id == subquery.c.id)

            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            if filter is not None:
                query = query.filter(filter)
            if order_by is not None:
                query = query.order_by(*order_by)

            result = await session.execute(query)
            return result.unique().scalars().all()

    @classmethod
    async def count(cls, filter=None, join_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(func.count(distinct(cls.id)))
            if join_with is not None:
                query = cls.build_joined(query, join_with)
            if filter is not None:
                query = query.filter(filter)
            result = await session.execute(query)
            return result.scalar()

    @classmethod
    async def find_one_or_none(cls, filter, joinedload_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            query = query.filter(filter)
            result = await session.execute(query)
            return result.unique().scalar_one_or_none()

    @classmethod
    async def find_one_or_fail(cls, filter, joinedload_with: List[str] = None, join_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls)
            if join_with:
                query = cls.build_joined(query, join_with)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            query = query.filter(filter)
            result = await session.execute(query)
            result = result.unique().scalar_one_or_none()
            if result is None:
                raise RecordNotFoundException(cls)
            return result

    @classmethod
    async def find_by_id(cls, record_id: str, joinedload_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            query = query.filter_by(id=record_id)
            result = await session.execute(query)
            return result.unique().scalar_one_or_none()

    @classmethod
    async def find_by_id_or_fail(cls, record_id: int, joinedload_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            query = query.filter_by(id=record_id)
            result = await session.execute(query)
            result = result.unique().scalar_one_or_none()
            if result is None:
                raise RecordNotFoundException(cls)
            return result

    @classmethod
    async def create(cls, joinedload_with: List[str] = None, **data):
        async with async_session_maker() as session:
            query = insert(cls).values(**data).returning(cls)
            res = await session.execute(query)
            await session.commit()

            if hasattr(cls, 'id'):
                # For Postgres
                res = res.scalar()
                last_id = res.id

                select_query = select(cls).where(cls.id == last_id)
                if joinedload_with:
                    for joinedload in joinedload_with:
                        select_query = select_query.options(cls.build_joinedload(joinedload))
                result = await session.execute(select_query)
                return result.unique().scalar_one()

    @classmethod
    async def get_or_create(cls, filter, joinedload_with: List[str] = None, **data):
        async with async_session_maker() as session:
            query = select(cls).filter(filter)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            result = await session.execute(query)
            result = result.unique().scalar_one_or_none()
            if not result:
                result = await cls.create(joinedload_with=joinedload_with, **data)
            return result

    @classmethod
    async def update(cls, record_id, joinedload_with: List[str] = None, **data):
        async with async_session_maker() as session:
            query = select(cls).filter_by(id=record_id)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            result = await session.execute(query)
            result = result.unique().scalar_one_or_none()
            if not result:
                raise RecordNotFoundException(cls)
            for key, value in data.items():
                setattr(result, key, value)
            await session.commit()
            return result

    @classmethod
    async def update_by_filter(cls, filter, joinedload_with: List[str] = None, **data):
        async with async_session_maker() as session:
            query = select(cls).filter(filter)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            result = await session.execute(query)
            result = result.unique().scalar_one_or_none()
            if not result:
                raise RecordNotFoundException(cls)
            for key, value in data.items():
                setattr(result, key, value)
            await session.commit()
            return result

    @classmethod
    async def delete(cls, record_id):
        async with async_session_maker() as session:
            query = select(cls).filter_by(id=record_id)
            result = await session.execute(query)
            result = result.scalar_one_or_none()
            if not result:
                raise RecordNotFoundException(cls)
            query = delete(cls).filter_by(id=record_id)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def delete_by_filter(cls, filter):
        async with async_session_maker() as session:
            query = delete(cls).filter(filter)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def bulk_create_records(cls, records: list):
        async with async_session_maker() as session:
            session.add_all(records)
            await session.commit()

    @classmethod
    async def bulk_update_records(cls, records):
        async with async_session_maker() as session:
            await session.execute(update(cls), records)
            await session.commit()

    @classmethod
    async def max(cls, field, filter=None):
        async with async_session_maker() as session:
            query = select(func.max(field))
            if filter is not None:
                query = query.filter(filter)
            result = await session.execute(query)
            return result.scalar()

    @classmethod
    async def first(cls, filter=None, order_by: List = None, joinedload_with: List[str] = None,
                    join_with: List[str] = None):
        async with async_session_maker() as session:
            query = select(cls).limit(1)
            if filter is not None:
                query = query.filter(filter)
            if order_by is not None:
                query = query.order_by(*order_by)
            if join_with:
                query = cls.build_joined(query, join_with)
            if joinedload_with:
                for joinedload in joinedload_with:
                    query = query.options(cls.build_joinedload(joinedload))
            result = await session.execute(query)
            return result.scalar_one_or_none()


class Base(DeclarativeBase, BaseRepository):
    pass
