# Architecture & Design Patterns

## Overview

This project demonstrates professional software engineering practices with strict separation of concerns, abstract interfaces, and clean architecture principles.

## Design Patterns Used

### 1. Repository Pattern

**Problem**: Direct database access scattered throughout code.

**Solution**: Abstract repository interface with concrete implementation.

\`\`\`python
# Abstract interface
class RepositoryInterface(ABC, Generic[T]):
    @abstractmethod
    async def create(self, item: T) -> T: ...
    
    @abstractmethod
    async def find_by_id(self, item_id: str) -> Optional[T]: ...

# Concrete implementation
class LaptopRepository(RepositoryInterface[Laptop]):
    async def create(self, item: Laptop) -> Laptop:
        # Actual database operation
\`\`\`

**Benefits:**
- Easy testing with mock repositories
- Database switching (MongoDB → PostgreSQL)
- Single responsibility principle

### 2. Parser Pattern

**Problem**: Web scraping logic tightly coupled to spider.

**Solution**: Abstract parser with website-specific implementations.

\`\`\`python
class BaseParser(ABC):
    @abstractmethod
    def parse_list_page(self, response) -> List[Dict]: ...
    
    @abstractmethod
    def parse_product_page(self, response) -> Dict: ...

class TrendyolLaptopParser(BaseParser):
    # Trendyol-specific selectors and logic
\`\`\`

**Benefits:**
- Add new websites without modifying spider
- Reusable across multiple spiders
- Tested independently

### 3. Singleton Pattern

**Problem**: Multiple database connections can cause resource leaks.

**Solution**: Singleton pattern ensures one connection per application.

\`\`\`python
class DatabaseManager:
    _instance: Optional["DatabaseManager"] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
\`\`\`

**Benefits:**
- Single database connection
- Consistent state
- Thread-safe initialization

### 4. Dependency Injection

**Problem**: Hard dependencies make testing difficult.

**Solution**: Dependencies provided at runtime.

\`\`\`python
# FastAPI dependency
async def get_laptop_repository() -> LaptopRepository:
    return LaptopRepository()

# Route using DI
@app.get("/laptops")
async def list_laptops(
    repository: LaptopRepository = Depends(get_laptop_repository)
):
    # Use injected repository
\`\`\`

**Benefits:**
- Easy mocking for tests
- Loose coupling
- Flexible configuration

### 5. Factory Pattern (Implicit)

**Problem**: Complex object creation scattered.

**Solution**: Centralized configuration and object creation.

\`\`\`python
class Config:
    MONGODB_URL = os.getenv("MONGODB_URL")
    SCRAPY_TIMEOUT = int(os.getenv("SCRAPY_TIMEOUT"))
    # ... other config
\`\`\`

## Data Flow

### Scraping Flow

\`\`\`
start_urls
    ↓
parse() → Find product links
    ↓
parse_product() → Extract details
    ↓
TrendyolLaptopParser.parse_product_page()
    ↓
Pipeline: LaptopValidationPipeline
    - Pydantic validation
    - Exception handling
    ↓
Pipeline: LaptopDatabasePipeline
    - Repository.create()
    - Duplicate detection
    - MongoDB insert
    ↓
Complete
\`\`\`

### API Request Flow

\`\`\`
HTTP Request
    ↓
FastAPI Route Handler
    ↓
Dependency: get_laptop_repository()
    ↓
LaptopRepository.find_all() / search()
    ↓
Beanie ORM → MongoDB Query
    ↓
Response Serialization (Pydantic)
    ↓
JSON Response
\`\`\`

## Error Handling

### Exception Hierarchy

\`\`\`
Exception
└── ScraperException
    ├── DatabaseException
    │   └── DuplicateItemException
    ├── ValidationException
    └── NetworkException
\`\`\`

**Usage:**

\`\`\`python
try:
    await repository.create(laptop)
except DuplicateItemException:
    logger.warning(f"Duplicate: {laptop.url}")
except DatabaseException as e:
    logger.error(f"DB Error: {e}")
\`\`\`

## Testing Strategy

### Unit Tests

- **Purpose**: Test individual components in isolation
- **Tools**: pytest, unittest.mock
- **Coverage**: Models, parsers, validators

\`\`\`python
def test_valid_laptop_creation(sample_laptop_dto):
    """Models validate correct data."""
    assert sample_laptop_dto.price > 0
\`\`\`

### Integration Tests

- **Purpose**: Test component interactions
- **Tools**: pytest-asyncio, test fixtures
- **Coverage**: Repository CRUD, database constraints

\`\`\`python
@pytest.mark.asyncio
async def test_create_laptop_prevents_duplicates():
    """Repository prevents duplicate URLs."""
    await repository.create(laptop)
    with pytest.raises(DuplicateItemException):
        await repository.create(laptop)
\`\`\`

## Performance Optimizations

### Database Indexes

\`\`\`python
class LaptopDocument(Document):
    url: Indexed(str, unique=True)  # Unique index
    
    class Settings:
        indexes = [
            "product_name",
            "brand", 
            "price"
        ]
\`\`\`

**Impact:**
- URL uniqueness: O(1) duplicate detection
- Brand filtering: O(log n) vs O(n)
- Price range queries: Efficient B-tree traversal

### Async/Await

\`\`\`python
# Non-blocking I/O operations
async def create(self, item: Laptop) -> Laptop:
    doc = LaptopDocument(**item.dict())
    saved_doc = await doc.insert()  # Async DB call
\`\`\`

### Scrapy Concurrency

\`\`\`python
CONCURRENT_REQUESTS = 16  # Parallel downloads
DOWNLOAD_DELAY = 1        # Respectful throttling
\`\`\`

## Code Quality Standards

### Type Hints

\`\`\`python
# Every function is fully typed
async def create(self, item: Laptop) -> Laptop:
    """Type-safe, IDE autocomplete, runtime validation."""

# Complex types
async def find_all(self) -> List[Laptop]:
    """Return type explicitly declared."""
\`\`\`

### Documentation

\`\`\`python
def validate_price(price: str) -> float:
    """
    Validate and convert price string.
    
    Args:
        price: Price string with optional currency.
    
    Returns:
        Numeric price value.
    
    Raises:
        ValidationException: If invalid.
    """
\`\`\`

### PEP8 Compliance

- Line length: 100 characters (black)
- Import sorting (isort)
- Naming conventions (snake_case)
- Docstring format (Google style)

## Extensibility

### Adding a New Website

1. Create new parser class:

\`\`\`python
class AmazonLaptopParser(BaseParser):
    def parse_list_page(self, response):
        # Amazon-specific selectors
        
    def parse_product_page(self, response):
        # Amazon-specific extraction
\`\`\`

2. Create new spider:

\`\`\`python
class AmazonLaptopsSpider(Spider):
    parser = AmazonLaptopParser()
\`\`\`

3. Run both spiders:

\`\`\`bash
scrapy crawl trendyol_laptops
scrapy crawl amazon_laptops
\`\`\`

### Switching Databases

\`\`\`python
# Current: MongoDB with Beanie
class LaptopRepository(RepositoryInterface[Laptop]):
    async def create(self, item: Laptop) -> Laptop:
        doc = LaptopDocument(**item.dict())
        await doc.insert()

# Future: PostgreSQL (same interface)
class LaptopRepository(RepositoryInterface[Laptop]):
    async def create(self, item: Laptop) -> Laptop:
        query = "INSERT INTO laptops ..."
        async with db.acquire() as conn:
            await conn.execute(query, ...)
\`\`\`

The API code remains unchanged due to repository abstraction!
