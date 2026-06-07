"""Restaurant API endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.restaurant import RestaurantDetail, RestaurantSummary
from app.services.restaurant_service import RestaurantService

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


@router.get("", response_model=List[RestaurantSummary])
def list_restaurants(
    city: Optional[str] = Query(None, description="Filter by city"),
    category: Optional[str] = Query(None, description="Filter by establishment type"),
    status: Optional[str] = Query(None, description="Filter by status (Open, Closed)"),
    search: Optional[str] = Query(None, description="Search name or address"),
    risk_level: Optional[str] = Query(None, description="Filter by risk level"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[RestaurantSummary]:
    """List restaurants with optional filters and pagination."""
    service = RestaurantService(db)
    return service.list_restaurants(
        city=city,
        category=category,
        status=status,
        search=search,
        risk_level=risk_level,
        skip=skip,
        limit=limit,
    )


@router.get("/{restaurant_id}", response_model=RestaurantDetail)
def get_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db),
) -> RestaurantDetail:
    """Get restaurant details with inspection history."""
    service = RestaurantService(db)
    restaurant = service.get_restaurant(restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant
