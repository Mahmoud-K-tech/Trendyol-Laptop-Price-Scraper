

from typing import Optional

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient as AsyncClient, AsyncIOMotorDatabase as AsyncDatabase

from src.config import Config
from src.exceptions import DatabaseException


class DatabaseManager:


    _instance: Optional["DatabaseManager"] = None
    _client: Optional[AsyncClient] = None
    _db: Optional[AsyncDatabase] = None

    def __new__(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def connect(self) -> None:
        try:
            self._client = AsyncClient(Config.MONGODB_URL)
            self._db = self._client[Config.MONGODB_DB_NAME]

            
            from src.database.documents import LaptopDocument

            await init_beanie(
                database=self._db,
                document_models=[LaptopDocument],
            )
            print(f" Connected to MongoDB: {Config.MONGODB_DB_NAME}")
        except Exception as error:
            raise DatabaseException(
                f"Failed to connect to MongoDB: {str(error)}"
            ) from error

    async def disconnect(self) -> None:
        """Close MongoDB connection."""
        if self._client:
            self._client.close()
            print(" Disconnected from MongoDB")

    @property
    def db(self) -> AsyncDatabase:
        """Get the database instance."""
        if self._db is None:
            raise DatabaseException("Database not connected. Call connect() first.")
        return self._db

    @property
    def client(self) -> AsyncClient:
        """Get the MongoDB client instance."""
        if self._client is None:
            raise DatabaseException(
                "Database client not initialized. Call connect() first."
            )
        return self._client
