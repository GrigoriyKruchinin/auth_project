import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.config import get_settings
from app.db.seed import seed_data

logger = logging.getLogger(__name__)

settings = get_settings()
DATABASE_URL = settings.DATABASE_URL

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session():
    session = async_session()
    try:
        logger.debug("Создана новая сессия БД")
        yield session
        await session.commit()
        logger.debug("Транзакция успешно зафиксирована")
    except Exception as e:
        await session.rollback()
        logger.error("Ошибка транзакции, выполнен откат: %s", e, exc_info=True)
        raise
    finally:
        await session.close()
        logger.debug("Сессия БД закрыта")


async def init_db():
    try:
        async with engine.begin() as conn:
            from app.db.base import Base

            await conn.run_sync(Base.metadata.create_all)
            logger.info("Таблицы созданы")

        # Создаём сессию для сидов
        async with async_session() as session:
            await seed_data(session)
            logger.info("Тестовые данные добавлены")

        logger.info("БД успешно инициализирована")
    except Exception as e:
        logger.error("Ошибка инициализации БД: %s", e, exc_info=True)
        raise


async def close_db():
    await engine.dispose()
    logger.info("Пул соединений с БД закрыт")
