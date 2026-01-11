"""
Tests for AI integration functionality.
"""
import pytest
from unittest.mock import Mock, patch
from ai_engine import AIEngine, AIProvider, AIConfig, create_ai_engine
from ai_recommendation_engine import AIRecommendationEngine
from ai_tradeoff_analyzer import AITradeoffAnalyzer
from models import OptionData, UserConstraints, BudgetLevel, Scale, ExpertiseLevel, Category
from datetime import datetime


@pytest.fixture
def sample_options():
    """Create sample options for testing."""
    return [
        OptionData(
            name="AWS S3",
            category=Category.CLOUD_STORAGE,
            pricing_model="Pay-per-use",
            scalability="Unlimited",
            ease_of_use=3,
            ecosystem_size="large",
            pros=["Highly scalable", "Rich ecosystem", "Reliable"],
            cons=["Complex pricing", "Learning curve"],
            typical_use_cases=["Web applications", "Data backup", "Content distribution"]
        ),
        OptionData(
            name="Google Cloud Storage",
            category=Category.CLOUD_STORAGE,
            pricing_model="Pay-per-use",
            scalability="Unlimited",
            ease_of_use=4,
            ecosystem_size="medium",
            pros=["User-friendly", "Good documentation", "Competitive pricing"],
            cons=["Smaller ecosystem", "Fewer integrations"],
            typical_use_cases=["Web applications", "Mobile apps", "Analytics"]
        )
    ]


@pytest.fixture
def sample_constraints():
    """Create sample constraints for testing."""
    return UserConstraints(
        budget_level=BudgetLevel.LOW,
        expected_scale=Scale.SMALL,
        team_expertise=ExpertiseLevel.BEGINNER,
        priorities={
            "cost": 5,
            "ease_of_use": 4,
            "performance": 2,
            "scalability": 2
        }
    )


def test_create_ai_engine():
    """Test AI engine creation."""
    # Test Groq engine creation
    engine = create_ai_engine("groq", "test_key", "test_model")
    assert engine.config.provider == AIProvider.GROQ
    assert engine.config.api_key == "test_key"
    assert engine.config.model == "test_model"
    
    # Test default model selection
    engine_default = create_ai_engine("groq", "test_key")
    assert engine_default.config.model == "meta-llama/llama-4-scout-17b-16e-instruct"


def test_ai_engine_fallback():
    """Test AI engine fallback behavior."""
    config = AIConfig(
        provider=AIProvider.GROQ,
        api_key="invalid_key",
        model="test_model"
    )
    
    engine = AIEngine(config)
    
    # Test fallback comparison
    sample_options = [
        OptionData(
            name="Test Option",
            category=Category.DATABASE,
            pricing_model="Free",
            scalability="Good",
            ease_of_use=4,
            ecosystem_size="medium",
            pros=["Easy to use"],
            cons=["Limited features"],
            typical_use_cases=["Small projects"]
        )
    ]
    
    sample_constraints = UserConstraints(
        budget_level=BudgetLevel.LOW,
        expected_scale=Scale.SMALL,
        team_expertise=ExpertiseLevel.BEGINNER,
        priorities={"cost": 5, "ease_of_use": 4, "performance": 2, "scalability": 2}
    )
    
    # This should not raise an exception and should return fallback data
    result = engine.generate_intelligent_comparison(sample_options, sample_constraints)
    assert isinstance(result, dict)
    assert "key_differentiators" in result


def test_ai_recommendation_engine_without_ai(sample_options, sample_constraints):
    """Test AI recommendation engine without AI backend."""
    # Test without AI engine
    engine = AIRecommendationEngine(ai_engine=None)
    assert not engine.use_ai
    
    recommendations = engine.generate_enhanced_recommendations(
        sample_options, sample_constraints
    )
    
    assert len(recommendations) > 0
    assert recommendations[0].option_name in ["AWS S3", "Google Cloud Storage"]
    assert recommendations[0].ai_insights is None


def test_ai_tradeoff_analyzer_without_ai(sample_options, sample_constraints):
    """Test AI trade-off analyzer without AI backend."""
    analyzer = AITradeoffAnalyzer(ai_engine=None)
    assert not analyzer.use_ai
    
    tradeoff = analyzer.analyze_smart_tradeoffs(
        sample_options[0], sample_options[1], sample_constraints
    )
    
    assert tradeoff.option_a == "AWS S3"
    assert tradeoff.option_b == "Google Cloud Storage"
    assert len(tradeoff.choosing_a_gains) > 0
    assert len(tradeoff.choosing_a_sacrifices) > 0
    assert 0 <= tradeoff.significance_score <= 1


@patch('ai_engine.Groq')
def test_ai_engine_with_mock_groq(mock_groq_class, sample_options, sample_constraints):
    """Test AI engine with mocked Groq client."""
    # Mock the Groq client
    mock_client = Mock()
    mock_groq_class.return_value = mock_client
    
    # Mock the response
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = '{"key_differentiators": {"AWS S3": "Enterprise-grade"}, "hidden_considerations": ["Cost optimization"], "performance_insights": {"AWS S3": "High performance"}, "future_outlook": {"AWS S3": "Stable"}}'
    
    mock_client.chat.completions.create.return_value = mock_response
    
    # Create AI engine
    config = AIConfig(
        provider=AIProvider.GROQ,
        api_key="test_key",
        model="test_model"
    )
    
    engine = AIEngine(config)
    
    # Test comparison
    result = engine.generate_intelligent_comparison(sample_options, sample_constraints)
    
    assert "key_differentiators" in result
    assert "AWS S3" in result["key_differentiators"]
    assert mock_client.chat.completions.create.called


def test_ai_recommendation_engine_insights(sample_options, sample_constraints):
    """Test AI recommendation engine insights generation."""
    engine = AIRecommendationEngine(ai_engine=None)
    
    insights = engine.generate_smart_comparison_insights(sample_options, sample_constraints)
    
    assert "key_differentiators" in insights
    assert "constraint_alignment" in insights
    assert "ai_powered" in insights
    assert insights["ai_powered"] is False


def test_contextual_advice_without_ai(sample_options, sample_constraints):
    """Test contextual advice generation without AI."""
    engine = AIRecommendationEngine(ai_engine=None)
    
    advice = engine.generate_contextual_advice(
        sample_options, 
        sample_constraints, 
        "Building a photo sharing app"
    )
    
    assert "strategic_insights" in advice
    assert "tactical_recommendations" in advice
    assert "risk_mitigation" in advice
    assert len(advice["strategic_insights"]) > 0


def test_tradeoff_summary(sample_options, sample_constraints):
    """Test trade-off summary generation."""
    analyzer = AITradeoffAnalyzer(ai_engine=None)
    
    summary = analyzer.generate_tradeoff_summary(sample_options, sample_constraints)
    
    assert "total_comparisons" in summary
    assert "significant_tradeoffs" in summary
    assert "key_insights" in summary
    assert "ai_powered" in summary
    assert summary["ai_powered"] is False
    assert summary["total_comparisons"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])