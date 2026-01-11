"""
Core data models for The Referee application.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum


class BudgetLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Scale(Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class ExpertiseLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


class Category(Enum):
    CLOUD_STORAGE = "cloud_storage"
    DATABASE = "database"
    FRAMEWORK = "framework"
    API = "api"
    HOSTING = "hosting"
    MONITORING = "monitoring"


@dataclass
class UserConstraints:
    """User-specified constraints and priorities."""
    budget_level: BudgetLevel
    expected_scale: Scale
    team_expertise: ExpertiseLevel
    priorities: Dict[str, int]  # priority_name -> score (1-5)


@dataclass
class Recommendation:
    """Basic recommendation structure."""
    option_name: str
    explanation: str
    conditions: List[str]
    alternatives: Dict[str, str]  # option_name -> condition
    confidence_score: float


@dataclass
class RecommendationResult:
    """Result containing recommendations and analysis."""
    primary_recommendation: Recommendation
    alternative_recommendations: List[Recommendation]
    constraint_sensitivity: Dict[str, str]


@dataclass
class TradeoffAnalysis:
    """Basic trade-off analysis between two options."""
    option_a: str
    option_b: str
    gains_choosing_a: List[str]
    sacrifices_choosing_a: List[str]
    significance_score: float


@dataclass
class ComparisonTable:
    """Structured comparison table."""
    headers: List[str]
    rows: List[Dict[str, str]]
    options: List[str]


@dataclass
class DetailedAnalysis:
    """Detailed analysis for each option."""
    option_analyses: Dict[str, Dict[str, any]]


@dataclass
class ComparisonResult:
    """Complete comparison result."""
    comparison_table: ComparisonTable
    detailed_analysis: DetailedAnalysis
    tradeoff_analysis: List[TradeoffAnalysis]
    recommendations: RecommendationResult


@dataclass
class OptionData:
    """Represents a technical option with all its characteristics."""
    name: str
    category: Category
    pricing_model: str
    scalability: str
    ease_of_use: int  # 1-5 scale (1=difficult, 5=very easy)
    ecosystem_size: str  # "small", "medium", "large"
    pros: List[str]
    cons: List[str]
    typical_use_cases: List[str]
    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class AIInsights:
    """AI-generated insights for enhanced analysis."""
    key_differentiators: Dict[str, str]
    hidden_considerations: List[str]
    performance_insights: Dict[str, str]
    future_outlook: Dict[str, str]
    strategic_insights: List[str]
    risk_assessment: Dict[str, str]


@dataclass
class EnhancedRecommendation:
    """AI-enhanced recommendation with detailed reasoning."""
    option_name: str
    reasoning: str
    confidence: str  # "high", "medium", "low"
    key_benefits: List[str]
    alternative_scenarios: List[Dict[str, str]]
    implementation_strategy: str
    success_metrics: List[str]
    ai_insights: Optional[AIInsights] = None


@dataclass
class SmartTradeoffAnalysis:
    """AI-enhanced trade-off analysis."""
    option_a: str
    option_b: str
    choosing_a_gains: List[str]
    choosing_a_sacrifices: List[str]
    choosing_b_gains: List[str]
    choosing_b_sacrifices: List[str]
    contextual_factors: List[str]
    long_term_implications: str
    switching_costs: Dict[str, str]
    significance_score: float
    
    def __post_init__(self):
        """Validate data after initialization."""
        if not 1 <= self.ease_of_use <= 5:
            raise ValueError("ease_of_use must be between 1 and 5")
        if not self.name.strip():
            raise ValueError("name cannot be empty")
        if not self.pros:
            raise ValueError("pros list cannot be empty")
        if not self.cons:
            raise ValueError("cons list cannot be empty")


@dataclass
class UserConstraints:
    """User-specified constraints and priorities for comparison."""
    budget_level: BudgetLevel
    expected_scale: Scale
    team_expertise: ExpertiseLevel
    priorities: Dict[str, int]  # factor -> weight (1-5)
    
    def __post_init__(self):
        """Validate constraints after initialization."""
        required_priorities = {"cost", "performance", "ease_of_use", "scalability"}
        if not all(priority in self.priorities for priority in required_priorities):
            raise ValueError(f"All priorities must be specified: {required_priorities}")
        
        for priority, weight in self.priorities.items():
            if not 1 <= weight <= 5:
                raise ValueError(f"Priority weight for {priority} must be between 1 and 5")


@dataclass
class ComparisonTable:
    """Structured comparison table data."""
    headers: List[str]
    rows: List[Dict[str, str]]
    options: List[str]


@dataclass
class DetailedAnalysis:
    """Detailed analysis for each option."""
    option_analyses: Dict[str, Dict[str, any]]  # option_name -> analysis_data


@dataclass
class TradeoffAnalysis:
    """Trade-off analysis between two options."""
    option_a: str
    option_b: str
    gains_choosing_a: List[str]
    sacrifices_choosing_a: List[str]
    significance_score: float  # 0.0-1.0, higher = more significant
    
    def __post_init__(self):
        """Validate trade-off analysis."""
        if not 0.0 <= self.significance_score <= 1.0:
            raise ValueError("significance_score must be between 0.0 and 1.0")
        if not self.gains_choosing_a:
            raise ValueError("gains_choosing_a cannot be empty")
        if not self.sacrifices_choosing_a:
            raise ValueError("sacrifices_choosing_a cannot be empty")


@dataclass
class Recommendation:
    """A conditional recommendation for an option."""
    option_name: str
    explanation: str
    conditions: List[str]  # Conditions under which this is recommended
    alternatives: Dict[str, str]  # alternative_option -> condition_for_alternative
    confidence_score: float  # 0.0-1.0


@dataclass
class RecommendationResult:
    """Complete recommendation analysis."""
    primary_recommendation: Recommendation
    alternative_recommendations: List[Recommendation]
    constraint_sensitivity: Dict[str, str]  # constraint -> impact_explanation


@dataclass
class ComparisonResult:
    """Complete comparison result containing all analysis."""
    comparison_table: ComparisonTable
    detailed_analysis: DetailedAnalysis
    tradeoff_analysis: List[TradeoffAnalysis]
    recommendations: RecommendationResult
    generated_at: datetime = field(default_factory=datetime.now)