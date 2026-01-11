"""
Pytest configuration and fixtures for The Referee tests.
"""
import pytest
from datetime import datetime
from models import (
    OptionData, UserConstraints, Category, BudgetLevel, 
    Scale, ExpertiseLevel, TradeoffAnalysis, Recommendation
)


@pytest.fixture
def sample_option_data():
    """Sample option data for testing."""
    return OptionData(
        name="AWS S3",
        category=Category.CLOUD_STORAGE,
        pricing_model="Pay-per-use with multiple storage classes",
        scalability="Virtually unlimited",
        ease_of_use=3,
        ecosystem_size="large",
        pros=["Mature service", "Extensive documentation", "Large ecosystem"],
        cons=["Complex pricing", "Steep learning curve"],
        typical_use_cases=["Web applications", "Data backup", "Content distribution"],
        last_updated=datetime.now()
    )


@pytest.fixture
def sample_user_constraints():
    """Sample user constraints for testing."""
    return UserConstraints(
        budget_level=BudgetLevel.LOW,
        expected_scale=Scale.MEDIUM,
        team_expertise=ExpertiseLevel.INTERMEDIATE,
        priorities={
            "cost": 5,
            "performance": 3,
            "ease_of_use": 4,
            "scalability": 3
        }
    )


@pytest.fixture
def sample_tradeoff_analysis():
    """Sample trade-off analysis for testing."""
    return TradeoffAnalysis(
        option_a="AWS S3",
        option_b="Google Cloud Storage",
        gains_choosing_a=["Larger ecosystem", "More third-party integrations"],
        sacrifices_choosing_a=["Higher complexity", "Steeper learning curve"],
        significance_score=0.7
    )


@pytest.fixture
def sample_recommendation():
    """Sample recommendation for testing."""
    return Recommendation(
        option_name="Google Cloud Storage",
        explanation="Best fits your low budget and ease of use priorities",
        conditions=["Budget is primary concern", "Team prefers simple interfaces"],
        alternatives={
            "AWS S3": "If you need extensive third-party integrations",
            "Azure Blob Storage": "If you're using Microsoft ecosystem"
        },
        confidence_score=0.8
    )