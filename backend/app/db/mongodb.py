# app/db/mongodb.py

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings
from app.core.logger import logger


class MongoDBClient:
    """
    Manages the Motor (async MongoDB) client lifecycle.

    Motor clients are designed to be created once and reused.
    Creating a new client per request is an anti-pattern that
    exhausts connection pool resources.
    """

    def __init__(self) -> None:
        self._client: AsyncIOMotorClient | None = None
        self._db: AsyncIOMotorDatabase | None = None

    async def connect(self) -> None:
        """
        Initialize the MongoDB client and verify the connection
        with a ping command. Called once during app startup.
        """
        logger.info("Connecting to MongoDB...")

        self._client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000,  # Fail fast if unreachable
        )
        self._db = self._client[settings.MONGODB_DB_NAME]

        # Ping verifies the connection is actually live.
        # Without this, Motor is lazy — it won't connect until
        # the first real operation, which could fail silently.
        await self._client.admin.command("ping")

        logger.info(f"MongoDB connected — database: {settings.MONGODB_DB_NAME}")

    async def disconnect(self) -> None:
        """
        Close the MongoDB client. Called during app shutdown.
        """
        if self._client:
            self._client.close()
            logger.info("MongoDB connection closed.")

    def get_database(self) -> AsyncIOMotorDatabase:
        """
        Return the active database handle.

        Raises RuntimeError if called before connect().
        This is intentional — callers should never receive
        a None database handle silently.
        """
        if self._db is None:
            raise RuntimeError(
                "MongoDB is not connected. "
                "Ensure connect() was called during app startup."
            )
        return self._db

    @property
    def is_connected(self) -> bool:
        return self._client is not None and self._db is not None


# Module-level singleton.
mongodb_client = MongoDBClient()


def get_database() -> AsyncIOMotorDatabase:
    """
    Module-level convenience function.
    Used as a FastAPI dependency in route handlers.

    Usage:
        db: AsyncIOMotorDatabase = Depends(get_database)
    """
    return mongodb_client.get_database()