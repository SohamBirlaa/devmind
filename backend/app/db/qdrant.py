# app/db/qdrant.py

from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse

from app.core.config import settings
from app.core.logger import logger


class QdrantConnection:
    """
    Manages the Qdrant client lifecycle.

    Qdrant's Python client is synchronous by default.
    For Phase 1, this is acceptable — connection verification
    happens once at startup, and vector operations (Phase 4+)
    will use async wrappers or thread pool execution.
    """

    def __init__(self) -> None:
        self._client: QdrantClient | None = None

    def connect(self) -> None:
        """
        Initialize the Qdrant client and verify the connection
        by fetching cluster info. Called once during app startup.
        """
        logger.info("Connecting to Qdrant...")

        self._client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            timeout=10,
        )

        # Verify the connection is live by fetching cluster info.
        # get_collections() is the lightest available health check.
        self._client.get_collections()

        logger.info("Qdrant connected.")

    def disconnect(self) -> None:
        """
        Close the Qdrant client. Called during app shutdown.
        """
        if self._client:
            self._client.close()
            logger.info("Qdrant connection closed.")

    def get_client(self) -> QdrantClient:
        """
        Return the active Qdrant client.

        Raises RuntimeError if called before connect().
        """
        if self._client is None:
            raise RuntimeError(
                "Qdrant is not connected. "
                "Ensure connect() was called during app startup."
            )
        return self._client

    @property
    def is_connected(self) -> bool:
        return self._client is not None


# Module-level singleton.
qdrant_connection = QdrantConnection()


def get_qdrant_client() -> QdrantClient:
    """
    Module-level convenience function.
    Used as a FastAPI dependency in route handlers.

    Usage:
        qdrant: QdrantClient = Depends(get_qdrant_client)
    """
    return qdrant_connection.get_client()