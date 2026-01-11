"""
Property-based tests for comparison engine validation.
Feature: tech-referee, Properties 1-3: Option validation and error handling
"""
import pytest
import tempfile
import os
from hypothesis import given, strategies as st
from knowledge_base import KnowledgeBase
from comparison_engine import ComparisonEngine
from models import OptionData, UserConstraints, Category, BudgetLevel, Scale, ExpertiseLevel


# Hypothesis strategies
category_strategy = st.sampled_from(list(Category))
valid_name_strategy = st.text(min_size=1).filter(lambda x: x.strip())
invalid_name_strategy = st.one_of(
    st.just(""),
    st.just("   "),
    st.just("\t\n"),
)
budget_strategy = st.sampled_from(list(BudgetLevel))
scale_strategy = st.sampled_from(list(Scale))
expertise_strategy = st.sampled_from(list(ExpertiseLevel))
priority_weight_strategy = st.integers(min_value=1, max_value=5)
non_empty_list_strategy = st.lists(st.text(min_size=1), min_size=1)


@given(
    option_name=valid_name_strategy,
    category=category_strategy
)
def test_option_data_capture_consistency(option_name, category):
    """
    Property 1: Option Data Capture Consistency
    For any valid option name and category pair, when a user adds an option, 
    the system should capture and store both the name and category accurately.
    Validates: Requirements 1.2
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        engine = ComparisonEngine(kb)
        
        # Create valid option data
        option = OptionData(
            name=option_name,
            category=category,
            pricing_model="test pricing",
            scalability="test scalability",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["test pro"],
            cons=["test con"],
            typical_use_cases=["test use case"]
        )
        
        # Add option to knowledge base
        add_result = kb.add_option(option)
        assert add_result is True
        
        # Verify option data capture consistency
        retrieved_option = kb.get_option_data(option_name)
        assert retrieved_option is not None
        assert retrieved_option.name == option_name
        assert retrieved_option.category == category
        
        # Verify engine can access the option
        available_options = engine.get_available_options()
        assert option_name in available_options
        
        # Verify validation works
        assert engine.validate_options([option_name]) is True
        
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    options_list=st.lists(valid_name_strategy, min_size=0, max_size=1, unique=True)
)
def test_minimum_options_validation(options_list):
    """
    Property 2: Minimum Options Validation
    For any list of options with fewer than 2 items, the validation should reject 
    the submission and require at least 2 options.
    Validates: Requirements 1.3
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        engine = ComparisonEngine(kb)
        
        # Add options to knowledge base if any
        for option_name in options_list:
            option = OptionData(
                name=option_name,
                category=Category.CLOUD_STORAGE,
                pricing_model="test",
                scalability="test",
                ease_of_use=3,
                ecosystem_size="medium",
                pros=["pro"],
                cons=["con"],
                typical_use_cases=["use case"]
            )
            kb.add_option(option)
        
        # Create valid constraints
        constraints = UserConstraints(
            budget_level=BudgetLevel.LOW,
            expected_scale=Scale.MEDIUM,
            team_expertise=ExpertiseLevel.INTERMEDIATE,
            priorities={
                "cost": 3,
                "performance": 3,
                "ease_of_use": 3,
                "scalability": 3
            }
        )
        
        # Test validation - should reject lists with < 2 options
        if len(options_list) < 2:
            with pytest.raises(ValueError, match="At least 2 options required for comparison"):
                engine.compare_options(options_list, constraints)
        else:
            # This case shouldn't occur with our strategy, but handle it
            result = engine.compare_options(options_list, constraints)
            assert result is not None
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    invalid_input_type=st.sampled_from([
        "empty_strings",
        "whitespace_only", 
        "nonexistent_options",
        "mixed_valid_invalid"
    ])
)
def test_invalid_input_error_handling(invalid_input_type):
    """
    Property 3: Invalid Input Error Handling
    For any invalid input (empty strings, null values, unsupported categories), 
    the system should display clear error messages and prevent submission.
    Validates: Requirements 1.4
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        engine = ComparisonEngine(kb)
        
        # Add a valid option for mixed cases
        valid_option = OptionData(
            name="ValidOption",
            category=Category.CLOUD_STORAGE,
            pricing_model="test",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"]
        )
        kb.add_option(valid_option)
        
        # Create valid constraints
        constraints = UserConstraints(
            budget_level=BudgetLevel.LOW,
            expected_scale=Scale.MEDIUM,
            team_expertise=ExpertiseLevel.INTERMEDIATE,
            priorities={
                "cost": 3,
                "performance": 3,
                "ease_of_use": 3,
                "scalability": 3
            }
        )
        
        # Test different types of invalid input
        if invalid_input_type == "empty_strings":
            invalid_options = ["", "ValidOption"]
            assert engine.validate_options(invalid_options) is False
            
        elif invalid_input_type == "whitespace_only":
            invalid_options = ["   ", "ValidOption"]
            assert engine.validate_options(invalid_options) is False
            
        elif invalid_input_type == "nonexistent_options":
            invalid_options = ["NonExistentOption1", "NonExistentOption2"]
            assert engine.validate_options(invalid_options) is False
            
            # Should raise error when trying to compare
            with pytest.raises(ValueError, match="not found in knowledge base"):
                engine.compare_options(invalid_options, constraints)
                
        elif invalid_input_type == "mixed_valid_invalid":
            invalid_options = ["ValidOption", "NonExistentOption"]
            assert engine.validate_options(invalid_options) is False
            
            # Should raise error when trying to compare
            with pytest.raises(ValueError, match="not found in knowledge base"):
                engine.compare_options(invalid_options, constraints)
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


def test_empty_options_list_handling():
    """
    Test that empty options list is handled gracefully.
    Validates: Requirements 1.4
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        engine = ComparisonEngine(kb)
        
        # Test empty list validation
        assert engine.validate_options([]) is False
        
        # Test None input handling
        assert engine.validate_options(None) is False
        
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    valid_options=st.lists(valid_name_strategy, min_size=2, max_size=5, unique=True),
    budget=budget_strategy,
    scale=scale_strategy,
    expertise=expertise_strategy
)
def test_valid_comparison_workflow(valid_options, budget, scale, expertise):
    """
    Test that valid inputs produce successful comparison results.
    Validates: Requirements 1.2, 1.3
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        engine = ComparisonEngine(kb)
        
        # Add all options to knowledge base
        for option_name in valid_options:
            option = OptionData(
                name=option_name,
                category=Category.CLOUD_STORAGE,
                pricing_model="test pricing",
                scalability="test scalability",
                ease_of_use=3,
                ecosystem_size="medium",
                pros=["test pro"],
                cons=["test con"],
                typical_use_cases=["test use case"]
            )
            kb.add_option(option)
        
        # Create valid constraints
        constraints = UserConstraints(
            budget_level=budget,
            expected_scale=scale,
            team_expertise=expertise,
            priorities={
                "cost": 3,
                "performance": 3,
                "ease_of_use": 3,
                "scalability": 3
            }
        )
        
        # Should validate successfully
        assert engine.validate_options(valid_options) is True
        
        # Should produce comparison result
        result = engine.compare_options(valid_options, constraints)
        assert result is not None
        assert result.comparison_table is not None
        assert result.detailed_analysis is not None
        assert result.tradeoff_analysis is not None
        assert result.recommendations is not None
        
        # Verify all options are included in results
        assert len(result.comparison_table.options) == len(valid_options)
        for option_name in valid_options:
            assert option_name in result.comparison_table.options
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)