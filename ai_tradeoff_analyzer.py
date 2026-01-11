"""
AI-Enhanced Trade-off Analyzer for intelligent trade-off analysis.
"""
from typing import List, Dict, Optional
from itertools import combinations
from models import OptionData, SmartTradeoffAnalysis, UserConstraints
from ai_engine import AIEngine
from tradeoff_analyzer import TradeoffAnalyzer


class AITradeoffAnalyzer(TradeoffAnalyzer):
    """Enhanced trade-off analyzer with AI capabilities."""
    
    def __init__(self, ai_engine: Optional[AIEngine] = None):
        """Initialize AI-enhanced trade-off analyzer."""
        super().__init__()
        self.ai_engine = ai_engine
        self.use_ai = ai_engine is not None
    
    def analyze_smart_tradeoffs(self, option_a: OptionData, option_b: OptionData,
                              constraints: UserConstraints) -> SmartTradeoffAnalysis:
        """
        Analyze trade-offs between two options with AI insights.
        
        Args:
            option_a: First option to compare
            option_b: Second option to compare
            constraints: User constraints for context
            
        Returns:
            SmartTradeoffAnalysis with AI-enhanced insights
        """
        if self.use_ai:
            try:
                # Get AI-powered trade-off analysis
                ai_analysis = self.ai_engine.generate_tradeoff_insights(option_a, option_b, constraints)
                
                return SmartTradeoffAnalysis(
                    option_a=option_a.name,
                    option_b=option_b.name,
                    choosing_a_gains=ai_analysis.get("choosing_a_over_b", {}).get("gains", []),
                    choosing_a_sacrifices=ai_analysis.get("choosing_a_over_b", {}).get("sacrifices", []),
                    choosing_b_gains=ai_analysis.get("choosing_b_over_a", {}).get("gains", []),
                    choosing_b_sacrifices=ai_analysis.get("choosing_b_over_a", {}).get("sacrifices", []),
                    contextual_factors=ai_analysis.get("contextual_factors", []),
                    long_term_implications=ai_analysis.get("long_term_implications", ""),
                    switching_costs=ai_analysis.get("switching_costs", {}),
                    significance_score=self._calculate_ai_significance_score(ai_analysis, option_a, option_b)
                )
            except Exception as e:
                print(f"AI trade-off analysis failed: {e}")
                return self._fallback_to_basic_analysis(option_a, option_b, constraints)
        else:
            return self._fallback_to_basic_analysis(option_a, option_b, constraints)
    
    def analyze_all_smart_tradeoffs(self, options: List[OptionData], 
                                  constraints: UserConstraints) -> List[SmartTradeoffAnalysis]:
        """
        Analyze trade-offs for all possible pairs with AI insights.
        
        Args:
            options: List of options to analyze
            constraints: User constraints for significance weighting
            
        Returns:
            List of SmartTradeoffAnalysis for all option pairs
        """
        smart_analyses = []
        
        # Generate all pairwise combinations
        for option_a, option_b in combinations(options, 2):
            analysis = self.analyze_smart_tradeoffs(option_a, option_b, constraints)
            smart_analyses.append(analysis)
        
        # Sort by significance score (highest first)
        smart_analyses.sort(key=lambda x: x.significance_score, reverse=True)
        
        return smart_analyses
    
    def get_most_significant_tradeoffs(self, options: List[OptionData], 
                                     constraints: UserConstraints,
                                     limit: int = 3) -> List[SmartTradeoffAnalysis]:
        """
        Get the most significant trade-offs with AI insights.
        
        Args:
            options: List of options to analyze
            constraints: User constraints for filtering
            limit: Maximum number of trade-offs to return
            
        Returns:
            List of most significant SmartTradeoffAnalysis
        """
        all_tradeoffs = self.analyze_all_smart_tradeoffs(options, constraints)
        return all_tradeoffs[:limit]
    
    def generate_tradeoff_summary(self, options: List[OptionData],
                                constraints: UserConstraints) -> Dict[str, any]:
        """
        Generate a comprehensive trade-off summary.
        
        Args:
            options: List of options being compared
            constraints: User constraints
            
        Returns:
            Summary of key trade-offs and insights
        """
        tradeoffs = self.analyze_all_smart_tradeoffs(options, constraints)
        
        if not tradeoffs:
            return {"summary": "No significant trade-offs identified", "key_insights": []}
        
        # Extract key insights
        key_insights = []
        common_factors = {}
        
        for tradeoff in tradeoffs[:3]:  # Top 3 most significant
            # Collect contextual factors
            for factor in tradeoff.contextual_factors:
                common_factors[factor] = common_factors.get(factor, 0) + 1
            
            # Add specific insights
            if tradeoff.significance_score > 0.7:
                key_insights.append(
                    f"Choosing {tradeoff.option_a} over {tradeoff.option_b} involves significant trade-offs"
                )
        
        # Find most common contextual factors
        top_factors = sorted(common_factors.items(), key=lambda x: x[1], reverse=True)[:3]
        
        summary = {
            "total_comparisons": len(tradeoffs),
            "significant_tradeoffs": len([t for t in tradeoffs if t.significance_score > 0.6]),
            "key_insights": key_insights,
            "common_factors": [factor for factor, _ in top_factors],
            "most_significant": tradeoffs[0] if tradeoffs else None,
            "ai_powered": self.use_ai
        }
        
        return summary
    
    def _calculate_ai_significance_score(self, ai_analysis: Dict, 
                                       option_a: OptionData, option_b: OptionData) -> float:
        """Calculate significance score based on AI analysis."""
        base_score = 0.5  # Base significance
        
        # Factor in number of gains/sacrifices
        a_gains = len(ai_analysis.get("choosing_a_over_b", {}).get("gains", []))
        a_sacrifices = len(ai_analysis.get("choosing_a_over_b", {}).get("sacrifices", []))
        b_gains = len(ai_analysis.get("choosing_b_over_a", {}).get("gains", []))
        b_sacrifices = len(ai_analysis.get("choosing_b_over_a", {}).get("sacrifices", []))
        
        total_factors = a_gains + a_sacrifices + b_gains + b_sacrifices
        base_score += min(total_factors * 0.05, 0.3)
        
        # Factor in contextual factors
        contextual_factors = len(ai_analysis.get("contextual_factors", []))
        base_score += min(contextual_factors * 0.03, 0.15)
        
        # Factor in switching costs complexity
        switching_costs = ai_analysis.get("switching_costs", {})
        if any("high" in str(cost).lower() for cost in switching_costs.values()):
            base_score += 0.1
        
        # Factor in long-term implications
        long_term = ai_analysis.get("long_term_implications", "")
        if len(long_term) > 100:  # Substantial implications
            base_score += 0.05
        
        return min(1.0, base_score)
    
    def _fallback_to_basic_analysis(self, option_a: OptionData, option_b: OptionData,
                                  constraints: UserConstraints) -> SmartTradeoffAnalysis:
        """Fallback to basic analysis when AI is unavailable."""
        # Use parent class method for basic analysis
        basic_analysis = self.analyze_tradeoffs(option_a, option_b)
        
        # Convert to smart analysis format
        return SmartTradeoffAnalysis(
            option_a=option_a.name,
            option_b=option_b.name,
            choosing_a_gains=basic_analysis.gains_choosing_a,
            choosing_a_sacrifices=basic_analysis.sacrifices_choosing_a,
            choosing_b_gains=self._reverse_gains(basic_analysis.sacrifices_choosing_a, option_b),
            choosing_b_sacrifices=self._reverse_sacrifices(basic_analysis.gains_choosing_a, option_a),
            contextual_factors=self._generate_basic_contextual_factors(option_a, option_b, constraints),
            long_term_implications=self._generate_basic_long_term_implications(option_a, option_b),
            switching_costs={"a_to_b": "moderate", "b_to_a": "moderate"},
            significance_score=basic_analysis.significance_score
        )
    
    def _reverse_gains(self, sacrifices_a: List[str], option_b: OptionData) -> List[str]:
        """Generate gains for option B based on sacrifices of option A."""
        gains_b = []
        
        for sacrifice in sacrifices_a:
            if "difficult" in sacrifice.lower():
                gains_b.append(f"Easier to use than alternative")
            elif "smaller ecosystem" in sacrifice.lower():
                gains_b.append(f"Larger ecosystem and community")
            elif "performance" in sacrifice.lower():
                gains_b.append(f"Better performance characteristics")
        
        # Add specific benefits of option B
        if option_b.ease_of_use >= 4:
            gains_b.append("High ease of use")
        if option_b.ecosystem_size == "large":
            gains_b.append("Rich ecosystem support")
        
        return gains_b[:3]  # Limit to 3 gains
    
    def _reverse_sacrifices(self, gains_a: List[str], option_a: OptionData) -> List[str]:
        """Generate sacrifices for option B based on gains of option A."""
        sacrifices_b = []
        
        for gain in gains_a:
            if "easier" in gain.lower():
                sacrifices_b.append("Steeper learning curve")
            elif "ecosystem" in gain.lower():
                sacrifices_b.append("Smaller ecosystem")
            elif "performance" in gain.lower():
                sacrifices_b.append("Potentially lower performance")
        
        return sacrifices_b[:3]  # Limit to 3 sacrifices
    
    def _generate_basic_contextual_factors(self, option_a: OptionData, option_b: OptionData,
                                         constraints: UserConstraints) -> List[str]:
        """Generate basic contextual factors."""
        factors = []
        
        if constraints.budget_level == BudgetLevel.LOW:
            factors.append("Budget constraints significantly impact choice")
        
        if constraints.team_expertise == ExpertiseLevel.BEGINNER:
            factors.append("Team expertise level affects implementation difficulty")
        
        if constraints.expected_scale == Scale.LARGE:
            factors.append("Large scale requirements influence architecture decisions")
        
        # Priority-based factors
        if constraints.priorities.get("ease_of_use", 3) >= 4:
            factors.append("Ease of use is a critical factor")
        
        if constraints.priorities.get("performance", 3) >= 4:
            factors.append("Performance requirements drive technical choices")
        
        return factors
    
    def _generate_basic_long_term_implications(self, option_a: OptionData, 
                                             option_b: OptionData) -> str:
        """Generate basic long-term implications."""
        implications = []
        
        # Ecosystem implications
        if option_a.ecosystem_size != option_b.ecosystem_size:
            implications.append("ecosystem growth and third-party support")
        
        # Scalability implications
        if option_a.scalability != option_b.scalability:
            implications.append("future scaling requirements")
        
        # Ease of use implications
        ease_diff = abs(option_a.ease_of_use - option_b.ease_of_use)
        if ease_diff >= 2:
            implications.append("team productivity and maintenance costs")
        
        if implications:
            return f"This choice will impact {', '.join(implications)} over time."
        else:
            return "Both options have similar long-term implications."