"""
Trade-off analyzer for generating pairwise comparisons and significance analysis.
"""
from typing import List, Dict, Tuple
from itertools import combinations
from models import OptionData, TradeoffAnalysis, UserConstraints


class TradeoffAnalyzer:
    """Analyzes trade-offs between technical options."""
    
    def __init__(self):
        """Initialize trade-off analyzer."""
        pass
    
    def analyze_tradeoffs(self, option_a: OptionData, option_b: OptionData) -> TradeoffAnalysis:
        """
        Analyze trade-offs between two options.
        
        Args:
            option_a: First option to compare
            option_b: Second option to compare
            
        Returns:
            TradeoffAnalysis with gains and sacrifices
        """
        gains_choosing_a = []
        sacrifices_choosing_a = []
        
        # Compare ease of use
        if option_a.ease_of_use > option_b.ease_of_use:
            gains_choosing_a.append(f"Easier to use ({option_a.ease_of_use}/5 vs {option_b.ease_of_use}/5)")
        elif option_a.ease_of_use < option_b.ease_of_use:
            sacrifices_choosing_a.append(f"More difficult to use ({option_a.ease_of_use}/5 vs {option_b.ease_of_use}/5)")
        
        # Compare ecosystem size
        ecosystem_order = {"small": 1, "medium": 2, "large": 3}
        a_ecosystem = ecosystem_order.get(option_a.ecosystem_size, 2)
        b_ecosystem = ecosystem_order.get(option_b.ecosystem_size, 2)
        
        if a_ecosystem > b_ecosystem:
            gains_choosing_a.append(f"Larger ecosystem and community support")
        elif a_ecosystem < b_ecosystem:
            sacrifices_choosing_a.append(f"Smaller ecosystem and fewer integrations")
        
        # Compare specific pros and cons
        gains_choosing_a.extend(self._extract_unique_advantages(option_a, option_b))
        sacrifices_choosing_a.extend(self._extract_unique_disadvantages(option_a, option_b))
        
        # Ensure we have at least one gain and sacrifice
        if not gains_choosing_a:
            gains_choosing_a.append("Specific advantages based on use case requirements")
        if not sacrifices_choosing_a:
            sacrifices_choosing_a.append("Trade-offs in other areas may apply")
        
        # Calculate significance score
        significance = self._calculate_significance_score(option_a, option_b)
        
        return TradeoffAnalysis(
            option_a=option_a.name,
            option_b=option_b.name,
            gains_choosing_a=gains_choosing_a,
            sacrifices_choosing_a=sacrifices_choosing_a,
            significance_score=significance
        )
    
    def analyze_all_tradeoffs(self, options: List[OptionData], 
                            constraints: UserConstraints) -> List[TradeoffAnalysis]:
        """
        Analyze trade-offs for all possible pairs of options.
        
        Args:
            options: List of options to analyze
            constraints: User constraints for significance weighting
            
        Returns:
            List of TradeoffAnalysis for all option pairs
        """
        tradeoff_analyses = []
        
        # Generate all pairwise combinations
        for option_a, option_b in combinations(options, 2):
            analysis = self.analyze_tradeoffs(option_a, option_b)
            
            # Adjust significance based on user constraints
            adjusted_analysis = self._adjust_significance_for_constraints(
                analysis, option_a, option_b, constraints
            )
            
            tradeoff_analyses.append(adjusted_analysis)
        
        # Sort by significance score (highest first)
        tradeoff_analyses.sort(key=lambda x: x.significance_score, reverse=True)
        
        return tradeoff_analyses
    
    def get_significant_tradeoffs(self, options: List[OptionData], 
                                constraints: UserConstraints) -> List[TradeoffAnalysis]:
        """
        Get the most significant trade-offs based on user constraints.
        
        Args:
            options: List of options to analyze
            constraints: User constraints for filtering
            
        Returns:
            List of most significant TradeoffAnalysis
        """
        all_tradeoffs = self.analyze_all_tradeoffs(options, constraints)
        
        # Return top 3 most significant trade-offs
        return all_tradeoffs[:3]
    
    def _extract_unique_advantages(self, option_a: OptionData, option_b: OptionData) -> List[str]:
        """Extract unique advantages of option_a over option_b."""
        advantages = []
        
        # Look for unique pros in option_a
        a_pros_lower = [pro.lower() for pro in option_a.pros]
        b_pros_lower = [pro.lower() for pro in option_b.pros]
        
        for pro in option_a.pros:
            # Check if this advantage is unique or significantly different
            if not any(keyword in b_pros_lower for keyword in pro.lower().split()[:3]):
                advantages.append(pro)
        
        return advantages[:3]  # Limit to top 3 advantages
    
    def _extract_unique_disadvantages(self, option_a: OptionData, option_b: OptionData) -> List[str]:
        """Extract unique disadvantages of option_a compared to option_b."""
        disadvantages = []
        
        # Look for cons in option_a that option_b doesn't have
        a_cons_lower = [con.lower() for con in option_a.cons]
        b_cons_lower = [con.lower() for con in option_b.cons]
        
        for con in option_a.cons:
            # Check if this disadvantage is unique to option_a
            if not any(keyword in b_cons_lower for keyword in con.lower().split()[:3]):
                disadvantages.append(con)
        
        return disadvantages[:3]  # Limit to top 3 disadvantages
    
    def _calculate_significance_score(self, option_a: OptionData, option_b: OptionData) -> float:
        """Calculate significance score for the trade-off between two options."""
        score = 0.0
        
        # Ease of use difference contributes to significance
        ease_diff = abs(option_a.ease_of_use - option_b.ease_of_use)
        score += ease_diff * 0.2  # Max 1.0 contribution
        
        # Ecosystem size difference
        ecosystem_order = {"small": 1, "medium": 2, "large": 3}
        a_ecosystem = ecosystem_order.get(option_a.ecosystem_size, 2)
        b_ecosystem = ecosystem_order.get(option_b.ecosystem_size, 2)
        ecosystem_diff = abs(a_ecosystem - b_ecosystem)
        score += ecosystem_diff * 0.15  # Max 0.3 contribution
        
        # Category difference (different categories = more significant)
        if option_a.category != option_b.category:
            score += 0.3
        
        # Number of unique pros/cons differences
        unique_pros_a = len(self._extract_unique_advantages(option_a, option_b))
        unique_cons_a = len(self._extract_unique_disadvantages(option_a, option_b))
        unique_pros_b = len(self._extract_unique_advantages(option_b, option_a))
        unique_cons_b = len(self._extract_unique_disadvantages(option_b, option_a))
        
        total_unique_factors = unique_pros_a + unique_cons_a + unique_pros_b + unique_cons_b
        score += min(total_unique_factors * 0.05, 0.25)  # Max 0.25 contribution
        
        # Ensure score is between 0.1 and 1.0
        return max(0.1, min(1.0, score))
    
    def _adjust_significance_for_constraints(self, analysis: TradeoffAnalysis,
                                           option_a: OptionData, option_b: OptionData,
                                           constraints: UserConstraints) -> TradeoffAnalysis:
        """Adjust significance score based on user constraints."""
        base_score = analysis.significance_score
        adjustment = 0.0
        
        # Adjust based on ease of use priority
        ease_priority = constraints.priorities.get("ease_of_use", 3)
        if ease_priority >= 4:  # High priority
            ease_diff = abs(option_a.ease_of_use - option_b.ease_of_use)
            adjustment += ease_diff * 0.1
        
        # Adjust based on cost priority and pricing models
        cost_priority = constraints.priorities.get("cost", 3)
        if cost_priority >= 4:  # High priority
            if self._has_cost_implications(option_a, option_b):
                adjustment += 0.15
        
        # Adjust based on team expertise
        if constraints.team_expertise.value == "beginner":
            # Beginners care more about ease of use differences
            ease_diff = abs(option_a.ease_of_use - option_b.ease_of_use)
            adjustment += ease_diff * 0.05
        
        # Apply adjustment
        adjusted_score = min(1.0, base_score + adjustment)
        
        return TradeoffAnalysis(
            option_a=analysis.option_a,
            option_b=analysis.option_b,
            gains_choosing_a=analysis.gains_choosing_a,
            sacrifices_choosing_a=analysis.sacrifices_choosing_a,
            significance_score=adjusted_score
        )
    
    def _has_cost_implications(self, option_a: OptionData, option_b: OptionData) -> bool:
        """Check if there are significant cost implications between options."""
        cost_keywords = ["free", "open source", "pay-per-use", "subscription", "licensing"]
        
        a_pricing_lower = option_a.pricing_model.lower()
        b_pricing_lower = option_b.pricing_model.lower()
        
        # Check if pricing models have different cost structures
        a_has_cost_keywords = any(keyword in a_pricing_lower for keyword in cost_keywords)
        b_has_cost_keywords = any(keyword in b_pricing_lower for keyword in cost_keywords)
        
        return a_has_cost_keywords != b_has_cost_keywords or "free" in a_pricing_lower != "free" in b_pricing_lower