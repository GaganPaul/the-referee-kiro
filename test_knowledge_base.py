"""
Property-based tests for knowledge base data validation and error handling.
Feature: tech-referee, Property 17: Data Validation and Error Handling
"""
import pytest
import os
import tempfile
from datetime import datetime
from hypothesis import given, strategies as st
from knowledge_base import KnowledgeBase
from models import OptionData, Category


# Hypothesis strategies
category_strategy = st.sampled_from(list(Category))
valid_name_strategy = st.text(min_size=1).filter(lambda x: x.strip())
invalid_name_strategy = st.one_of(
    st.just(""),
    st.just("   "),
    st.just("\t\n"),
)
ease_of_use_strategy = st.integers(min_value=1, max_value=5)
invalid_ease_of_use_strategy = st.one_of(
    st.integers(max_value=0),
    st.integers(min_value=6)
)
non_empty_list_strategy = st.lists(st.text(min_size=1), min_size=1)
empty_list_strategy = st.just([])


@given(
    name=valid_name_strategy,
    category=category_strategy,
    pricing_model=st.text(min_size=1),
    scalability=st.text(min_size=1),
    ease_of_use=ease_of_use_strategy,
    ecosystem_size=st.sampled_from(["small", "medium", "large"]),
    pros=non_empty_list_strategy,
    cons=non_empty_list_strategy,
    use_cases=non_empty_list_strategy
)
def test_knowledge_base_validates_complete_option_data(name, category, pricing_model, 
                                                     scalability, ease_of_use, ecosystem_size, 
                                                     pros, cons, use_cases):
    """
    Property 17: Data Validation and Error Handling
    For any complete and valid option data, the knowledge base should accept and store it correctly.
    Validates: Requirements 7.2, 7.5
    """
    # Create temporary knowledge base
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Create valid option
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
        
        # Should successfully add valid option
        result = kb.add_option(option)
        assert result is True
        
        # Should be able to retrieve the option
        retrieved = kb.get_option_data(name)
        assert retrieved is not None
        assert retrieved.name == name
        assert retrieved.category == category
        
        # Should validate that option exists
        assert kb.validate_option_exists(name) is True
        
    finally:
        # Clean up
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    invalid_name=invalid_name_strategy,
    category=category_strategy,
    ease_of_use=ease_of_use_strategy,
    pros=non_empty_list_strategy,
    cons=non_empty_list_strategy
)
def test_knowledge_base_handles_invalid_option_names(invalid_name, category, ease_of_use, pros, cons):
    """
    Property 17: Data Validation and Error Handling
    For any option with invalid name (empty or whitespace), the system should handle the error gracefully.
    Validates: Requirements 7.2, 7.5
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Should raise ValueError for invalid name during OptionData creation
        with pytest.raises(ValueError, match="name cannot be empty"):
            OptionData(
                name=invalid_name,
                category=category,
                pricing_model="test",
                scalability="test",
                ease_of_use=ease_of_use,
                ecosystem_size="medium",
                pros=pros,
                cons=cons,
                typical_use_cases=["test"]
            )
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    name=valid_name_strategy,
    category=category_strategy,
    invalid_ease_of_use=invalid_ease_of_use_strategy,
    pros=non_empty_list_strategy,
    cons=non_empty_list_strategy
)
def test_knowledge_base_handles_invalid_ease_of_use(name, category, invalid_ease_of_use, pros, cons):
    """
    Property 17: Data Validation and Error Handling
    For any option with invalid ease_of_use value, the system should handle the error gracefully.
    Validates: Requirements 7.2, 7.5
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Should raise ValueError for invalid ease_of_use during OptionData creation
        with pytest.raises(ValueError, match="ease_of_use must be between 1 and 5"):
            OptionData(
                name=name,
                category=category,
                pricing_model="test",
                scalability="test",
                ease_of_use=invalid_ease_of_use,
                ecosystem_size="medium",
                pros=pros,
                cons=cons,
                typical_use_cases=["test"]
            )
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    name=valid_name_strategy,
    category=category_strategy,
    ease_of_use=ease_of_use_strategy,
    empty_list_type=st.sampled_from(["pros", "cons"])
)
def test_knowledge_base_handles_empty_required_lists(name, category, ease_of_use, empty_list_type):
    """
    Property 17: Data Validation and Error Handling
    For any option with empty required lists (pros or cons), the system should handle the error gracefully.
    Validates: Requirements 7.2, 7.5
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Prepare data with one empty required list
        pros = [] if empty_list_type == "pros" else ["valid pro"]
        cons = [] if empty_list_type == "cons" else ["valid con"]
        
        # Should raise ValueError for empty required list
        expected_message = f"{empty_list_type} list cannot be empty"
        with pytest.raises(ValueError, match=expected_message):
            OptionData(
                name=name,
                category=category,
                pricing_model="test",
                scalability="test",
                ease_of_use=ease_of_use,
                ecosystem_size="medium",
                pros=pros,
                cons=cons,
                typical_use_cases=["test"]
            )
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(option_name=valid_name_strategy)
def test_knowledge_base_handles_missing_options_gracefully(option_name):
    """
    Property 17: Data Validation and Error Handling
    For any non-existent option name, the knowledge base should handle missing data gracefully.
    Validates: Requirements 7.2, 7.5
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Use a guaranteed non-existent option name by prefixing with "NONEXISTENT_"
        non_existent_name = f"NONEXISTENT_{option_name}"
        
        # Should return None for non-existent option
        result = kb.get_option_data(non_existent_name)
        assert result is None
        
        # Should return False for non-existent option validation
        exists = kb.validate_option_exists(non_existent_name)
        assert exists is False
        
        # Should return None for freshness of non-existent option
        freshness = kb.get_data_freshness(non_existent_name)
        assert freshness is None
        
        # Should handle update of non-existent option gracefully
        dummy_option = OptionData(
            name="dummy",
            category=Category.CLOUD_STORAGE,
            pricing_model="test",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"]
        )
        update_result = kb.update_option(option_name, dummy_option)
        assert update_result is False
        
        # Should handle removal of non-existent option gracefully
        remove_result = kb.remove_option(option_name)
        assert remove_result is False
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


def test_knowledge_base_handles_corrupted_data_file():
    """
    Test that knowledge base handles corrupted JSON data gracefully.
    Validates: Requirements 7.2, 7.5
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        # Write invalid JSON
        f.write('{"invalid": json content}')
        temp_file = f.name
    
    try:
        # Should create default data when JSON is corrupted
        kb = KnowledgeBase(temp_file)
        
        # Should have some default options
        all_options = kb.get_all_options()
        assert len(all_options) > 0
        
        # Should be able to operate normally
        categories = kb.get_supported_categories()
        assert len(categories) > 0
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


def test_knowledge_base_handles_missing_data_file():
    """
    Test that knowledge base handles missing data file gracefully.
    Validates: Requirements 7.2, 7.5
    """
    # Use a non-existent file path
    non_existent_file = "/tmp/non_existent_file_12345.json"
    
    # Should create default data when file doesn't exist
    kb = KnowledgeBase(non_existent_file)
    
    # Should have some default options
    all_options = kb.get_all_options()
    assert len(all_options) > 0
    
    # Should be able to operate normally
    categories = kb.get_supported_categories()
    assert len(categories) > 0
    
    # Clean up created file
    if os.path.exists(non_existent_file):
        os.unlink(non_existent_file)


@given(
    original_pricing=st.text(min_size=1),
    new_pricing=st.text(min_size=1),
    name=valid_name_strategy,
    category=category_strategy
)
def test_data_update_consistency_pricing(original_pricing, new_pricing, name, category):
    """
    Property 18: Data Update Consistency
    For any pricing update, the changes should be properly applied and reflected in subsequent retrievals.
    Validates: Requirements 7.3
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Create and add original option
        original_option = OptionData(
            name=name,
            category=category,
            pricing_model=original_pricing,
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"]
        )
        
        # Add original option
        add_result = kb.add_option(original_option)
        assert add_result is True
        
        # Get original timestamp
        original_freshness = kb.get_data_freshness(name)
        assert original_freshness is not None
        
        # Update pricing
        update_result = kb.update_pricing_info(name, new_pricing)
        assert update_result is True
        
        # Verify update was applied
        updated_option = kb.get_option_data(name)
        assert updated_option is not None
        assert updated_option.pricing_model == new_pricing
        
        # Verify timestamp was updated
        new_freshness = kb.get_data_freshness(name)
        assert new_freshness is not None
        assert new_freshness >= original_freshness
        
        # Verify other fields remained unchanged
        assert updated_option.name == name
        assert updated_option.category == category
        assert updated_option.scalability == "test"
        assert updated_option.ease_of_use == 3
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    original_pros=non_empty_list_strategy,
    new_pros=non_empty_list_strategy,
    original_cons=non_empty_list_strategy,
    new_cons=non_empty_list_strategy,
    name=valid_name_strategy,
    category=category_strategy
)
def test_data_update_consistency_features(original_pros, new_pros, original_cons, 
                                        new_cons, name, category):
    """
    Property 18: Data Update Consistency
    For any feature update, the changes should be properly applied and reflected in subsequent retrievals.
    Validates: Requirements 7.3
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Create and add original option
        original_option = OptionData(
            name=name,
            category=category,
            pricing_model="test pricing",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=original_pros,
            cons=original_cons,
            typical_use_cases=["use case"]
        )
        
        # Add original option
        add_result = kb.add_option(original_option)
        assert add_result is True
        
        # Update features
        update_result = kb.update_features(name, new_pros, new_cons)
        assert update_result is True
        
        # Verify update was applied
        updated_option = kb.get_option_data(name)
        assert updated_option is not None
        assert updated_option.pros == new_pros
        assert updated_option.cons == new_cons
        
        # Verify other fields remained unchanged
        assert updated_option.name == name
        assert updated_option.category == category
        assert updated_option.pricing_model == "test pricing"
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    name=valid_name_strategy,
    category=category_strategy,
    update_type=st.sampled_from(["pricing", "pros_only", "cons_only", "both_features"])
)
def test_data_update_consistency_partial_updates(name, category, update_type):
    """
    Property 18: Data Update Consistency
    For any partial update, only specified fields should change while others remain unchanged.
    Validates: Requirements 7.3
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Create original option
        original_option = OptionData(
            name=name,
            category=category,
            pricing_model="original pricing",
            scalability="original scalability",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["original pro"],
            cons=["original con"],
            typical_use_cases=["original use case"]
        )
        
        kb.add_option(original_option)
        
        # Perform different types of updates
        if update_type == "pricing":
            kb.update_pricing_info(name, "new pricing")
            updated = kb.get_option_data(name)
            assert updated.pricing_model == "new pricing"
            assert updated.pros == ["original pro"]
            assert updated.cons == ["original con"]
            
        elif update_type == "pros_only":
            kb.update_features(name, new_pros=["new pro"])
            updated = kb.get_option_data(name)
            assert updated.pros == ["new pro"]
            assert updated.cons == ["original con"]
            assert updated.pricing_model == "original pricing"
            
        elif update_type == "cons_only":
            kb.update_features(name, new_cons=["new con"])
            updated = kb.get_option_data(name)
            assert updated.cons == ["new con"]
            assert updated.pros == ["original pro"]
            assert updated.pricing_model == "original pricing"
            
        elif update_type == "both_features":
            kb.update_features(name, ["new pro"], ["new con"])
            updated = kb.get_option_data(name)
            assert updated.pros == ["new pro"]
            assert updated.cons == ["new con"]
            assert updated.pricing_model == "original pricing"
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)

@given(
    name=valid_name_strategy,
    category=category_strategy,
    days_old=st.integers(min_value=0, max_value=365)
)
def test_data_freshness_indication_consistency(name, category, days_old):
    """
    Property 19: Data Freshness Indication
    For any option with a known age, the freshness indicator should accurately reflect the data age.
    Validates: Requirements 7.4
    """
    from datetime import timedelta
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Create option with specific timestamp
        past_date = datetime.now() - timedelta(days=days_old)
        option = OptionData(
            name=name,
            category=category,
            pricing_model="test",
            scalability="test",
            ease_of_use=3,
            ecosystem_size="medium",
            pros=["pro"],
            cons=["con"],
            typical_use_cases=["use case"],
            last_updated=past_date
        )
        
        kb.add_option(option)
        
        # Get freshness indicator
        freshness_indicator = kb.get_freshness_indicator(name)
        assert freshness_indicator is not None
        
        # Verify indicator matches expected age category
        if days_old < 7:
            assert "Fresh" in freshness_indicator
        elif days_old < 30:
            assert "Recent" in freshness_indicator
        elif days_old < 90:
            assert "Moderate" in freshness_indicator
        else:
            assert "Stale" in freshness_indicator
        
        # Verify freshness timestamp is returned correctly
        retrieved_freshness = kb.get_data_freshness(name)
        assert retrieved_freshness is not None
        # Allow small time difference due to processing time
        time_diff = abs((retrieved_freshness - past_date).total_seconds())
        assert time_diff < 1.0  # Less than 1 second difference
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


@given(
    names=st.lists(valid_name_strategy, min_size=2, max_size=5, unique=True),
    threshold_days=st.integers(min_value=1, max_value=100)
)
def test_stale_options_detection_consistency(names, threshold_days):
    """
    Property 19: Data Freshness Indication
    For any set of options with different ages, stale option detection should correctly identify old options.
    Validates: Requirements 7.4
    """
    from datetime import timedelta
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        expected_stale = []
        expected_fresh = []
        
        for i, name in enumerate(names):
            # Create options with different ages
            days_old = (i * threshold_days // 2) + (threshold_days // 4)
            past_date = datetime.now() - timedelta(days=days_old)
            
            option = OptionData(
                name=name,
                category=Category.CLOUD_STORAGE,
                pricing_model="test",
                scalability="test",
                ease_of_use=3,
                ecosystem_size="medium",
                pros=["pro"],
                cons=["con"],
                typical_use_cases=["use case"],
                last_updated=past_date
            )
            
            kb.add_option(option)
            
            # Track expected stale vs fresh
            if days_old >= threshold_days:
                expected_stale.append(name)
            else:
                expected_fresh.append(name)
        
        # Get stale options
        stale_options = kb.get_stale_options(threshold_days)
        
        # Verify all expected stale options are detected
        for stale_name in expected_stale:
            assert stale_name in stale_options
        
        # Verify no fresh options are incorrectly marked as stale
        for fresh_name in expected_fresh:
            assert fresh_name not in stale_options
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


def test_freshness_indication_for_nonexistent_option():
    """
    Test that freshness indication handles non-existent options gracefully.
    Validates: Requirements 7.4
    """
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        kb = KnowledgeBase(temp_file)
        
        # Should return "Unknown" for non-existent option
        freshness = kb.get_freshness_indicator("nonexistent")
        assert freshness == "Unknown"
        
        # Should return None for freshness timestamp
        timestamp = kb.get_data_freshness("nonexistent")
        assert timestamp is None
    
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)