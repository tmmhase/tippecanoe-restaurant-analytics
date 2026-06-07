"""Analytics Pydantic schemas."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PassRateResponse(BaseModel):
    """Pass/fail rate analytics."""

    overall_pass_rate: float
    overall_failure_rate: float
    total_inspections: int
    total_passes: int
    total_failures: int
    by_city: List[Dict[str, Any]] = Field(default_factory=list)
    by_category: List[Dict[str, Any]] = Field(default_factory=list)


class TopViolationResponse(BaseModel):
    """Top violations analytics."""

    violations: List[Dict[str, Any]] = Field(default_factory=list)
    total_violations: int
    critical_violations: int
    critical_rate: float


class TrendResponse(BaseModel):
    """Compliance trend analytics."""

    trends: List[Dict[str, Any]] = Field(default_factory=list)
    avg_inspections_per_year: float
    compliance_improvement_pct: Optional[float] = None


class HotspotResponse(BaseModel):
    """Geographic hotspot analytics."""

    hotspots: List[Dict[str, Any]] = Field(default_factory=list)
    total_locations: int


class KPIResponse(BaseModel):
    """Dashboard KPI summary."""

    open_restaurants: int
    total_inspections: int
    overall_pass_rate: float
    critical_violations: int
    avg_risk_score: Optional[float] = None
    high_risk_count: int
    repeat_offenders: int
