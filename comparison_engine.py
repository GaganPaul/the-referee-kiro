"""
Core comparison engine for orchestrating technical option analysis.
Enhanced with AI capabilities for intelligent recommendations.
"""
from typing import List, Optional
from models import (
    UserConstraints, ComparisonResult, ComparisonTable, 
    DetailedAnalysis, OptionData, EnhancedRecommendation, SmartTradeoffAnalysis
)
from knowledge_base import KnowledgeBase
from analysis_generator import AnalysisGenerator
from tradeoff_analyzer import TradeoffAnalyzer
from recommendation_engine import RecommendationEngine
from ai_engine import AIEngine, create_ai_engine
from ai_recommendation_engine import AIRecommendationEngine
from ai_tradeoff_analyzer import AITradeoffAnalyzer


class ComparisonEngine:
    """Orchestrates the comparison workflow and coordinates between components."""
    
    def __init__(self, knowledge_base: KnowledgeBase, ai_engine: Optional[AIEngine] = None):
        """Initialize comparison engine with knowledge base and optional AI engine."""
        self.knowledge_base = knowledge_base
        self.analysis_generator = AnalysisGenerator(knowledge_base)
        
        # Initialize AI-enhanced or basic components
        if ai_engine:
            self.ai_engine = ai_engine
            self.recommendation_engine = AIRecommendationEngine(ai_engine)
            self.tradeoff_analyzer = AITradeoffAnalyzer(ai_engine)
            self.ai_enabled = True
        else:
            self.ai_engine = None
            self.recommendation_engine = RecommendationEngine()
            self.tradeoff_analyzer = TradeoffAnalyzer()
            self.ai_enabled = False
    
    @classmethod
    def create_with_ai(cls, knowledge_base: KnowledgeBase, provider: str, 
                      api_key: str, model: str = None):
        """
        Create comparison engine with AI capabilities.
        
        Args:
            knowledge_base: Knowledge base instance
            provider: AI provider ("groq", "openai", "anthropic")
            api_key: API key for the provider
            model: Model name (optional, uses defaults)
            
        Returns:
            ComparisonEngine with AI capabilities
        """
        ai_engine = create_ai_engine(provider, api_key, model)
        return cls(knowledge_base, ai_engine)
    
    def compare_options(self, options: List[str], constraints: UserConstraints) -> ComparisonResult:
        """
        Compare technical options based on user constraints.
        
        Args:
            options: List of option names to compare
            constraints: User-specified constraints and priorities
            
        Returns:
            Complete comparison result with analysis and recommendations
            
        Raises:
            ValueError: If validation fails
        """
        # Check minimum options first
        if len(options) < 2:
            raise ValueError("At least 2 options required for comparison")
        
        # Validate inputs with specific error messages
        if not self.validate_options(options):
            # Provide more specific error message
            for option_name in options:
                if not isinstance(option_name, str) or not option_name.strip():
                    raise ValueError("Invalid options provided")
                if not self.knowledge_base.validate_option_exists(option_name):
                    raise ValueError(f"Option '{option_name}' not found in knowledge base")
            raise ValueError("Invalid options provided")
        
        # Get option data
        option_data_list = []
        for option_name in options:
            option_data = self.knowledge_base.get_option_data(option_name)
            if not option_data:
                raise ValueError(f"Option '{option_name}' not found in knowledge base")
            option_data_list.append(option_data)
        
        # Generate comparison table
        comparison_table = self.analysis_generator.generate_comparison_table(option_data_list)
        
        # Generate detailed analysis
        detailed_analysis = self.analysis_generator.generate_detailed_analysis(option_data_list)
        
        # Generate trade-off analysis
        tradeoff_analysis = self.tradeoff_analyzer.analyze_all_tradeoffs(
            option_data_list, constraints
        )
        
        # Generate recommendations
        recommendations = self.recommendation_engine.generate_recommendations(
            option_data_list, constraints
        )
        
        return ComparisonResult(
            comparison_table=comparison_table,
            detailed_analysis=detailed_analysis,
            tradeoff_analysis=tradeoff_analysis,
            recommendations=recommendations
        )
    
    def compare_options_with_ai(self, options: List[str], constraints: UserConstraints,
                              user_context: Optional[str] = None) -> dict:
        """
        Compare technical options with AI-enhanced analysis.
        
        Args:
            options: List of option names to compare
            constraints: User-specified constraints and priorities
            user_context: Additional context about user's project
            
        Returns:
            Enhanced comparison result with AI insights
            
        Raises:
            ValueError: If validation fails
        """
        # Validate inputs
        if len(options) < 2:
            raise ValueError("At least 2 options required for comparison")
        
        if not self.validate_options(options):
            for option_name in options:
                if not isinstance(option_name, str) or not option_name.strip():
                    raise ValueError("Invalid options provided")
                if not self.knowledge_base.validate_option_exists(option_name):
                    raise ValueError(f"Option '{option_name}' not found in knowledge base")
        
        # Get option data
        option_data_list = []
        for option_name in options:
            option_data = self.knowledge_base.get_option_data(option_name)
            if not option_data:
                raise ValueError(f"Option '{option_name}' not found in knowledge base")
            option_data_list.append(option_data)
        
        # Generate enhanced analysis
        result = {
            "comparison_table": self.analysis_generator.generate_comparison_table(option_data_list),
            "detailed_analysis": self.analysis_generator.generate_detailed_analysis(option_data_list),
            "ai_enabled": self.ai_enabled
        }
        
        if self.ai_enabled:
            # AI-enhanced recommendations
            enhanced_recommendations = self.recommendation_engine.generate_enhanced_recommendations(
                option_data_list, constraints, user_context
            )
            result["enhanced_recommendations"] = enhanced_recommendations
            
            # AI-enhanced trade-off analysis
            smart_tradeoffs = self.tradeoff_analyzer.get_most_significant_tradeoffs(
                option_data_list, constraints
            )
            result["smart_tradeoffs"] = smart_tradeoffs
            
            # AI comparison insights
            comparison_insights = self.recommendation_engine.generate_smart_comparison_insights(
                option_data_list, constraints
            )
            result["comparison_insights"] = comparison_insights
            
            # Contextual advice if context provided
            if user_context:
                contextual_advice = self.recommendation_engine.generate_contextual_advice(
                    option_data_list, constraints, user_context
                )
                result["contextual_advice"] = contextual_advice
            
            # Trade-off summary
            tradeoff_summary = self.tradeoff_analyzer.generate_tradeoff_summary(
                option_data_list, constraints
            )
            result["tradeoff_summary"] = tradeoff_summary
        else:
            # Basic recommendations and trade-offs
            basic_recommendations = self.recommendation_engine.generate_recommendations(
                option_data_list, constraints
            )
            result["recommendations"] = basic_recommendations
            
            basic_tradeoffs = self.tradeoff_analyzer.analyze_all_tradeoffs(
                option_data_list, constraints
            )
            result["tradeoffs"] = basic_tradeoffs
        
        return result

    def validate_options(self, options: List[str]) -> bool:
        """
        Validate that all provided options exist in the knowledge base.
        
        Args:
            options: List of option names to validate
            
        Returns:
            True if all options are valid, False otherwise
        """
        if not options:
            return False
        
        for option_name in options:
            if not isinstance(option_name, str) or not option_name.strip():
                return False
            
            if not self.knowledge_base.validate_option_exists(option_name):
                return False
        
        return True
    
    def get_available_options(self) -> List[str]:
        """Get list of all available options for comparison."""
        return self.knowledge_base.get_all_option_names()
    
    def get_supported_categories(self) -> List[str]:
        """Get list of supported option categories."""
        return self.knowledge_base.get_supported_categories()
    
    def validate_constraints(self, constraints: UserConstraints) -> bool:
        """
        Validate user constraints.
        
        Args:
            constraints: User constraints to validate
            
        Returns:
            True if constraints are valid, False otherwise
        """
        try:
            # The UserConstraints dataclass already validates in __post_init__
            # This method provides additional validation if needed
            return True
        except Exception:
            return False