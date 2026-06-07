"""Shared pytest fixtures."""

import os
from datetime import date
from decimal import Decimal

import pytest

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql://tippecanoe:tippecanoe_secret@localhost:5433/tippecanoe_analytics",
)


def _postgres_available() -> bool:
    """Check if PostgreSQL is reachable."""
    try:
        from sqlalchemy import create_engine, text

        engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine.dispose()
        return True
    except Exception:
        return False


POSTGRES_AVAILABLE = _postgres_available()


@pytest.fixture(scope="session")
def db_engine():
    """Create database engine for API integration tests."""
    if not POSTGRES_AVAILABLE:
        pytest.skip("PostgreSQL not available")

    from sqlalchemy import create_engine

    from app.database.session import Base

    engine = create_engine(os.environ["DATABASE_URL"])
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(db_engine):
    """Provide a transactional database session."""
    from sqlalchemy.orm import sessionmaker

    from app.models.inspection import Inspection
    from app.models.restaurant import Restaurant
    from app.models.risk_score import RiskScore
    from app.models.violation import Violation

    connection = db_engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=connection)
    session = SessionLocal()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """FastAPI test client with overridden DB dependency."""
    from fastapi.testclient import TestClient

    from app.database.session import get_db
    from app.main import app

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_restaurant(db_session):
    """Insert a sample restaurant."""
    from app.models.restaurant import Restaurant

    restaurant = Restaurant(
        establishment_num="TEST-001",
        name="Test Grill",
        address="123 Main St",
        city="Lafayette",
        state="IN",
        zip_code="47901",
        category="Food Service",
        status="Open",
        latitude=Decimal("40.4167"),
        longitude=Decimal("-86.8753"),
    )
    db_session.add(restaurant)
    db_session.flush()
    return restaurant


@pytest.fixture
def sample_inspections(db_session, sample_restaurant):
    """Insert sample inspections."""
    from app.models.inspection import Inspection

    inspections = [
        Inspection(
            restaurant_id=sample_restaurant.restaurant_id,
            inspection_date=date(2024, 1, 15),
            inspection_type="Routine",
            result="Pass",
            no_violations=True,
        ),
        Inspection(
            restaurant_id=sample_restaurant.restaurant_id,
            inspection_date=date(2024, 6, 20),
            inspection_type="Routine",
            result="Fail",
            priority_count=2,
            core_count=1,
        ),
        Inspection(
            restaurant_id=sample_restaurant.restaurant_id,
            inspection_date=date(2025, 1, 10),
            inspection_type="Follow-Up",
            result="Pass",
        ),
    ]
    for insp in inspections:
        db_session.add(insp)
    db_session.flush()
    return inspections


@pytest.fixture
def sample_violations(db_session, sample_inspections):
    """Insert sample violations."""
    from app.models.violation import Violation

    fail_insp = sample_inspections[1]
    violations = [
        Violation(
            inspection_id=fail_insp.inspection_id,
            violation_code="V101",
            violation_description="Food not protected from contamination",
            violation_category="Priority",
            critical_flag=True,
        ),
        Violation(
            inspection_id=fail_insp.inspection_id,
            violation_code="V202",
            violation_description="Floors not clean",
            violation_category="Core",
            critical_flag=False,
        ),
    ]
    for v in violations:
        db_session.add(v)
    db_session.flush()
    return violations


@pytest.fixture
def sample_risk_score(db_session, sample_restaurant):
    """Insert a sample risk score."""
    from app.models.risk_score import RiskScore

    score = RiskScore(
        restaurant_id=sample_restaurant.restaurant_id,
        risk_score=Decimal("75.50"),
        risk_level="Medium Risk",
        critical_violations_count=1,
        inspection_count=3,
    )
    db_session.add(score)
    db_session.flush()
    return score
