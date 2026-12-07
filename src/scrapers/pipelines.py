
from typing import Any, Dict, Optional
from scrapy import Spider
from scrapy.exceptions import DropItem
from src.database.repositories import LaptopRepository
from src.exceptions import DuplicateItemException
from src.models.base import Laptop

class LaptopValidationPipeline:
    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        try:
            laptop = Laptop(**item)
            return laptop.model_dump()
        except ValueError as error:
            spider.logger.error(f"Validation error: {str(error)}")
            raise DropItem(f"Invalid item: {str(error)}")

class LaptopDatabasePipeline:
    def __init__(self) -> None:
        self.repository: Optional[LaptopRepository] = None
        self._db_connected = False

    def open_spider(self, spider: Spider) -> None:
        pass

    def close_spider(self, spider: Spider) -> None:
        pass

    async def _ensure_connection(self, spider):
        if not self._db_connected:
            try:
                from src.database.connection import DatabaseManager
                db_manager = DatabaseManager()
                await db_manager.connect()
                self.repository = LaptopRepository()
                self._db_connected = True
                spider.logger.info("✅ Database Connected inside Pipeline")
            except Exception as error:
                spider.logger.error(f"❌ DB Connection Failed: {error}")

    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        await self._ensure_connection(spider)

        if not self.repository:
            raise DropItem("Repo not ready")

        try:
            laptop = Laptop(**item)
            await self.repository.create(laptop)
            spider.logger.info(f"💾 SAVED: {laptop.product_name[:40]}...")
            return item
        except DuplicateItemException:
            raise DropItem("Duplicate")
        except Exception as error:
            spider.logger.error(f"Save Error: {str(error)}")
            raise DropItem(f"Database error")