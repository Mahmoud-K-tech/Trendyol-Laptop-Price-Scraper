import math
from pydantic import BaseModel

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query

from src.api.dependencies import get_laptop_repository
from src.api.schemas import (
    LaptopResponse,
    LaptopFilterRequest,
    PaginatedResponse,
)
from src.database.repositories import LaptopRepository
from src.exceptions import DatabaseException

router = APIRouter(prefix="/api/v1/laptops", tags=["laptops"])


@router.get("", response_model=PaginatedResponse)
async def list_laptops(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    repository: LaptopRepository = Depends(get_laptop_repository),
) -> PaginatedResponse:
    """
    List all laptops with pagination.

    Query Parameters:
    - skip: Number of items to skip (default: 0)
    - limit: Maximum items per page (default: 10, max: 100)
    """
    try:
        laptops = await repository.find_all()
        total = len(laptops)

        paginated = laptops[skip : skip + limit]
        responses = [
            LaptopResponse(**laptop.model_dump()) for laptop in paginated
        ]

        return PaginatedResponse(
            total=total,
            skip=skip,
            limit=limit,
            items=responses,
        )
    except DatabaseException as error:
        raise HTTPException(status_code=500, detail=f"Database error: {str(error)}")


@router.get("/search", response_model=PaginatedResponse)
async def search_laptops(
    brand: str | None = Query(None),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    min_rating: float | None = Query(None, ge=0, le=5),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    repository: LaptopRepository = Depends(get_laptop_repository),
) -> PaginatedResponse:
    """
    Search laptops with multiple filters.

    Query Parameters:
    - brand: Filter by brand name
    - min_price: Minimum price filter
    - max_price: Maximum price filter
    - min_rating: Minimum rating filter
    - skip: Number of items to skip
    - limit: Maximum items per page
    """
    try:
        laptops = await repository.find_all()

        # Apply filters
        filtered = laptops

        if brand:
            filtered = [l for l in filtered if l.brand.lower() == brand.lower()]

        if min_price is not None:
            filtered = [l for l in filtered if l.price >= min_price]

        if max_price is not None:
            filtered = [l for l in filtered if l.price <= max_price]

        if min_rating is not None:
            filtered = [
                l
                for l in filtered
                if l.rating is not None and l.rating >= min_rating
            ]

        # Paginate
        total = len(filtered)
        paginated = filtered[skip : skip + limit]

        responses = [
            LaptopResponse(**laptop.model_dump()) for laptop in paginated
        ]

        return PaginatedResponse(
            total=total,
            skip=skip,
            limit=limit,
            items=responses,
        )
    except DatabaseException as error:
        raise HTTPException(status_code=500, detail=f"Database error: {str(error)}")


@router.get("/brand/{brand}", response_model=List[LaptopResponse])
async def get_by_brand(
    brand: str,
    repository: LaptopRepository = Depends(get_laptop_repository),
) -> List[LaptopResponse]:
    """
    Get all laptops from a specific brand.

    Path Parameters:
    - brand: Brand name
    """
    try:
        laptops = await repository.find_all()
        filtered = [l for l in laptops if l.brand.lower() == brand.lower()]

        return [LaptopResponse(**l.model_dump()) for l in filtered]
    except DatabaseException as error:
        raise HTTPException(status_code=500, detail=f"Database error: {str(error)}")

# --- Anomaly Detection Schema ---
class AnomalyResult(BaseModel):
    product_name: str
    brand: str
    price: float
    brand_mean: float
    z_score: float
    verdict: str

# --- Anomaly Detection Endpoint ---
@router.get("/analysis/anomalies", response_model=List[AnomalyResult])
async def get_price_anomalies(
    threshold: float = 2.0,
    repository: LaptopRepository = Depends(get_laptop_repository),
):
    """
    Detects pricing anomalies using Z-Score Analysis.
    (Bonus: Advanced Data Analysis)
    """
    laptops = await repository.find_all()
    
    # 1. Group by Brand
    brand_stats = {}
    for laptop in laptops:
        if laptop.brand not in brand_stats:
            brand_stats[laptop.brand] = {"prices": [], "items": []}
        brand_stats[laptop.brand]["prices"].append(laptop.price)
        brand_stats[laptop.brand]["items"].append(laptop)

    results = []

    # 2. Calculate Z-Score
    for brand, data in brand_stats.items():
        prices = data["prices"]
        if len(prices) < 2: continue

        mean = sum(prices) / len(prices)
        variance = sum([((x - mean) ** 2) for x in prices]) / len(prices)
        std_dev = math.sqrt(variance)

        if std_dev == 0: continue

        for item in data["items"]:
            z_score = (item.price - mean) / std_dev
            
            if abs(z_score) > threshold:
                results.append(AnomalyResult(
                    product_name=item.product_name,
                    brand=item.brand,
                    price=item.price,
                    brand_mean=round(mean, 2),
                    z_score=round(z_score, 2),
                    verdict="Overpriced" if z_score > 0 else "Underpriced"
                ))

    return results

@router.get("/{laptop_id}", response_model=LaptopResponse)
async def get_laptop(
    laptop_id: str,
    repository: LaptopRepository = Depends(get_laptop_repository),
) -> LaptopResponse:
    """
    Get a specific laptop by ID.

    Path Parameters:
    - laptop_id: MongoDB ObjectId
    """
    try:
        laptop = await repository.find_by_id(laptop_id)

        if not laptop:
            raise HTTPException(status_code=404, detail="Laptop not found")

        return LaptopResponse(**laptop.model_dump())
    except HTTPException:
        raise
    except DatabaseException as error:
        raise HTTPException(status_code=500, detail=f"Database error: {str(error)}")


@router.get("/stats/by-brand", response_model=dict)
async def stats_by_brand(
    repository: LaptopRepository = Depends(get_laptop_repository),
) -> dict:
    """
    Get statistics grouped by brand.

    Returns average price and rating per brand.
    """
    try:
        laptops = await repository.find_all()

        stats: dict = {}

        for laptop in laptops:
            if laptop.brand not in stats:
                stats[laptop.brand] = {
                    "count": 0,
                    "total_price": 0.0,
                    "avg_price": 0.0,
                    "avg_rating": None,
                    "total_rating": 0.0,
                    "rated_count": 0,
                }

            stats[laptop.brand]["count"] += 1
            stats[laptop.brand]["total_price"] += laptop.price
            stats[laptop.brand]["avg_price"] = (
                stats[laptop.brand]["total_price"] / stats[laptop.brand]["count"]
            )

            if laptop.rating:
                stats[laptop.brand]["total_rating"] += laptop.rating
                stats[laptop.brand]["rated_count"] += 1
                stats[laptop.brand]["avg_rating"] = (
                    stats[laptop.brand]["total_rating"]
                    / stats[laptop.brand]["rated_count"]
                )

        return stats
    except DatabaseException as error:
        raise HTTPException(status_code=500, detail=f"Database error: {str(error)}")
