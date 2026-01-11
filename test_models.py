"""
Property-based tests for data structure validation.
Feature: tech-referee, Property 16: Data Structure Validation
"""
import pytest
from hypothesis import given, strategies as st
from datetime import datetime
from models import (
    OptionData, UserConstraints, Category, BudgetLevel, 
    Scale, ExpertiseLevel, TradeoffAnalysis, Recommendation,
    ComparisonResult, RecommendationResult, ComparisonTable, DetailedAnalysis
)


# Hypothesis strategies for generating test data
category_strategy = st.sampled_from(list(Category))
budget_strategy = st.sampled_from(list(BudgetLevel))
scale_strategy = st.sampled_from(list(Scale))
expertise_strategy = st.sampled_from(list(ExpertiseLevel))

valid_name_strategy = st.text(min_size=1).filter(lambda x: x.strip())
ease_of_use_strategy = st.integers(min_value=1, max_value=5)
ecosystem_strategy = st.sampled_from(["small", "medium", "large"])
non_empty_list_strategy = st.lists(st.text(min_size=1), min_size=1)
priority_weight_strategy = st.integers(min_value=1, max_value=5)
significance_score_strategy = st.floats(min_value=0.0, max_value=1.0)
confidence_score_strategy = st.floats(min_value=0.0, max_value=1.0)


@given(
    name=valid_name_strategy,
    category=category_strategy,
    pricing_model=st.text(min_size=1),
    scalability=st.text(min_size=1),
    ease_of_use=ease_of_use_strategy,
    ecosystem_size=ecosystem_strategy,
    pros=non_empty_list_strategy,
    cons=non_empty_list_strategy,
    use_cases=non_empty_list_strategy
)
def test_option_data_structure_validation(name, category, pricing_model, scalability, 
                                        ease_of_use, ecosystem_size, pros, cons, use_cases):
    """
    Property 16: Data Structure Validation
    For any valid option data, the OptionData structure should validate and store all fields correctly.
    Validates: Requirements 7.1
    """
    # Create OptionData with valid inputs
    option = OptionData(
        name=name,
        category=category,
        pricing_model=pricing_model,
        scalability=scalability,
        ease_of_use=ease_of_use,
        ecosystem_size=ecosystem_size,
        pros=pros,
        cons=cons,
        typical_use_cases=use_cases
    )
    
    # Verify all fields are stored correctly
    assert option.name == name
    assert option.category == category
    assert option.pricing_model == pricing_model
    assert option.scalability == scalability
    assert option.ease_of_use == ease_of_use
    assert option.ecosystem_size == ecosystem_size
    assert option.pros == pros
    assert option.cons == cons
    assert option.typical_use_cases == use_cases
    assert isinstance(option.last_updated, datetime)


@given(
    budget=budget_strategy,
    scale=scale_strategy,
    expertise=expertise_strategy,
    cost_priority=priority_weight_strategy,
    performance_priority=priority_weight_strategy,
    ease_priority=priority_weight_strategy,
    scalability_priority=priority_weight_strategy
)
def test_user_constraints_structure_validation(budget, scale, expertise, cost_priority, 
                                             performance_priority, ease_priority, scalability_priority):
    """
    Property 16: Data Structure Validation
    For any valid user constraints, the UserConstraints structure should validate and store all fields correctly.
    Validates: Requirements 7.1
    """
    priorities = {
        "cost": cost_priority,
        "performance": performance_priority,
        "ease_of_use": ease_priority,
        "scalability": scalability_priority
    }
    
    constraints = UserConstraints(
        budget_level=budget,
        expected_scale=scale,
        team_expertise=expertise,
        priorities=priorities
    )
    
    # Verify all fields are stored correctly
    assert constraints.budget_level == budget
    assert constraints.expected_scale == scale
    assert constraints.team_expertise == expertise
    assert constraints.priorities == priorities


@given(
    option_a=valid_name_strategy,
    option_b=valid_name_strategy,
    gains=non_empty_list_strategy,
    sacrifices=non_empty_list_strategy,
    significance=significance_score_strategy
)
def test_tradeoff_analysis_structure_validation(option_a, option_b, gains, sacrifices, significance):
    """
    Property 16: Data Structure Validation
    For any valid trade-off data, the TradeoffAnalysis structure should validate and store all fields correctly.
    Validates: Requirements 7.1
    """
    tradeoff = TradeoffAnalysis(
        option_a=option_a,
        option_b=option_b,
        gains_choosing_a=gains,
        sacrifices_choosing_a=sacrifices,
        significance_score=significance
    )
    
    # Verify all fields are stored correctly
    assert tradeoff.option_a == option_a
    assert tradeoff.option_b == option_b
    assert tradeoff.gains_choosing_a == gains
    assert tradeoff.sacrifices_choosing_a == sacrifices
    assert tradeoff.significance_score == significance


@given(
    option_name=valid_name_strategy,
    explanation=st.text(min_size=1),
    conditions=non_empty_list_strategy,
    confidence=confidence_score_strategy
)
def test_recommendation_structure_validation(option_name, explanation, conditions, confidence):
    """
    Property 16: Data Structure Validation
    For any valid recommendation data, the Recommendation structure should validate and store all fields correctly.
    Validates: Requirements 7.1
    """
    alternatives = {"alternative": "condition"}
    
    recommendation = Recommendation(
        option_name=option_name,
        explanation=explanation,
        conditions=conditions,
        alternatives=alternatives,
        confidence_score=confidence
    )
    
    # Verify all fields are stored correctly
    assert recommendation.option_name == option_name
    assert recommendation.explanation == explanation
    assert recommendation.conditions == conditions
    assert recommendation.alternatives == alternatives
    assert recommendation.confidence_score == confidence


def test_invalid_option_data_validation():
    """Test that invalid OptionData raises appropriate validation errors."""
    # Test invalid ease_of_use
    with pytest.raises(ValueError, match="ease_of_use must be between 1 and 5"):
        OptionData(
            name="Test",
            category=Category.CLOUD_STORAGE,
            pricing_model="test",
            scalability="test",
            ease_of_use=6,  # Invalid
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"]
        )
    
    # Test empty name
    with pytest.raises(ValueError, match="name cannot be empty"):
        OptionData(
            name="   ",  # Empty after strip
            category=Category.CLOUD_STORAGE,
            pricing_model="test",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"]
        )
    
    # Test empty pros
    with pytest.raises(ValueError, match="pros list cannot be empty"):
        OptionData(
            name="Test",
            category=Category.CLOUD_STORAGE,
            pricing_model="test",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=[],  # Empty
            cons=["con"],
            typical_use_cases=["use case"]
        )


def test_invalid_user_constraints_validation():
    """Test that invalid UserConstraints raises appropriate validation errors."""
    # Test missing priority
    with pytest.raises(ValueError, match="All priorities must be specified"):
        UserConstraints(
            budget_level=BudgetLevel.LOW,
            expected_scale=Scale.MEDIUM,
            team_expertise=ExpertiseLevel.INTERMEDIATE,
            priorities={"cost": 3}  # Missing required priorities
        )
    
    # Test invalid priority weight
    with pytest.raises(ValueError, match="Priority weight for cost must be between 1 and 5"):
        UserConstraints(
            budget_level=BudgetLevel.LOW,
            expected_scale=Scale.MEDIUM,
            team_expertise=ExpertiseLevel.INTERMEDIATE,
            priorities={
                "cost": 6,  # Invalid
                "performance": 3,
                "ease_of_use": 4,
                "scalability": 3
            }
        )


def test_invalid_tradeoff_analysis_validation():
    """Test that invalid TradeoffAnalysis raises appropriate validation errors."""
    # Test invalid significance score
    with pytest.raises(ValueError, match="significance_score must be between 0.0 and 1.0"):
        TradeoffAnalysis(
            option_a="A",
            option_b="B",
            gains_choosing_a=["gain"],
            sacrifices_choosing_a=["sacrifice"],
            significance_score=1.5  # Invalid
        )
    
    # Test empty gains
    with pytest.raises(ValueError, match="gains_choosing_a cannot be empty"):
        TradeoffAnalysis(
            option_a="A",
            option_b="B",
            gains_choosing_a=[],  # Empty
            sacrifices_choosing_a=["sacrifice"],
            significance_score=0.5
        )