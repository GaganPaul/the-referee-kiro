"""
Recommendation engine for generating conditional recommendations.
"""
from typing import List, Dict
from models import (
    OptionData, UserConstraints, Recommendation, RecommendationResult,
    BudgetLevel, Scale, ExpertiseLevel
)


class RecommendationEngine:
    """Generates conditional recommendations based on user constraints."""
    
    def __init__(self):
        """Initialize recommendation engine."""
        pass
    
    def generate_recommendations(self, options: List[OptionData], 
                               constraints: UserConstraints) -> RecommendationResult:
        """
        Generate conditional recommendations for the given options and constraints.
        
        Args:
            options: List of options to evaluate
            constraints: User constraints and priorities
            
        Returns:
            RecommendationResult with primary and alternative recommendations
        """
        # Score all options based on constraints
        scored_options = self._score_options(options, constraints)
        
        # Generate primary recommendation
        primary_recommendation = self._generate_primary_recommendation(
            scored_options, constraints
        )
        
        # Generate alternative recommendations
        alternative_recommendations = self._generate_alternative_recommendations(
            scored_options, constraints, primary_recommendation.option_name
        )
        
        # Generate constraint sensitivity analysis
        constraint_sensitivity = self._analyze_constraint_sensitivity(
            scored_options, constraints
        )
        
        return RecommendationResult(
            primary_recommendation=primary_recommendation,
            alternative_recommendations=alternative_recommendations,
            constraint_sensitivity=constraint_sensitivity
        )
    
    def explain_conditions(self, recommendation: Recommendation) -> str:
        """
        Explain the conditions under which a recommendation applies.
        
        Args:
            recommendation: Recommendation to explain
            
        Returns:
            Detailed explanation string
        """
        explanation = f"The recommendation for {recommendation.option_name} applies when:\n"
        
        for condition in recommendation.conditions:
            explanation += f"• {condition}\n"
        
        if recommendation.alternatives:
            explanation += "\nConsider alternatives if:\n"
            for alt_option, alt_condition in recommendation.alternatives.items():
                explanation += f"• {alt_option}: {alt_condition}\n"
        
        return explanation
    
    def _score_options(self, options: List[OptionData], 
                      constraints: UserConstraints) -> List[Dict]:
        """Score options based on user constraints."""
        scored_options = []
        
        for option in options:
            score = self._calculate_option_score(option, constraints)
            
            scored_options.append({
                "option": option,
                "score": score,
                "fit_reasons": self._get_fit_reasons(option, constraints)
            })
        
        # Sort by score (highest first)
        scored_options.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_options
    
    def _calculate_option_score(self, option: OptionData, 
                              constraints: UserConstraints) -> float:
        """Calculate a score for an option based on constraints."""
        score = 0.0
        
        # Budget fit score
        budget_score = self._calculate_budget_fit(option, constraints.budget_level)
        score += budget_score * (constraints.priorities.get("cost", 3) / 5.0)
        
        # Ease of use score
        ease_score = option.ease_of_use / 5.0
        score += ease_score * (constraints.priorities.get("ease_of_use", 3) / 5.0)
        
        # Team expertise fit
        expertise_score = self._calculate_expertise_fit(option, constraints.team_expertise)
        score += expertise_score * 0.3  # Fixed weight for expertise fit
        
        # Scale fit score
        scale_score = self._calculate_scale_fit(option, constraints.expected_scale)
        score += scale_score * (constraints.priorities.get("scalability", 3) / 5.0)
        
        # Performance consideration (based on ecosystem and maturity)
        performance_score = self._calculate_performance_score(option)
        score += performance_score * (constraints.priorities.get("performance", 3) / 5.0)
        
        return min(5.0, score)  # Cap at 5.0
    
    def _calculate_budget_fit(self, option: OptionData, budget_level: BudgetLevel) -> float:
        """Calculate how well an option fits the budget."""
        pricing_lower = option.pricing_model.lower()
        
        if budget_level == BudgetLevel.LOW:
            if "free" in pricing_lower or "open source" in pricing_lower:
                return 1.0
            elif "pay-per-use" in pricing_lower:
                return 0.7
            else:
                return 0.3
        elif budget_level == BudgetLevel.MEDIUM:
            if "pay-per-use" in pricing_lower:
                return 1.0
            elif "subscription" in pricing_lower:
                return 0.8
            else:
                return 0.6
        else:  # HIGH budget
            return 1.0  # All options are affordable
    
    def _calculate_expertise_fit(self, option: OptionData, 
                               expertise_level: ExpertiseLevel) -> float:
        """Calculate how well an option fits team expertise."""
        if expertise_level == ExpertiseLevel.BEGINNER:
            return option.ease_of_use / 5.0
        elif expertise_level == ExpertiseLevel.INTERMEDIATE:
            # Intermediate teams can handle moderate complexity
            return min(1.0, (option.ease_of_use + 1) / 5.0)
        else:  # EXPERT
            # Expert teams can handle any complexity, might prefer powerful tools
            return 1.0
    
    def _calculate_scale_fit(self, option: OptionData, expected_scale: Scale) -> float:
        """Calculate how well an option fits expected scale."""
        scalability_lower = option.scalability.lower()
        
        if expected_scale == Scale.SMALL:
            return 1.0  # All options work for small scale
        elif expected_scale == Scale.MEDIUM:
            if "good" in scalability_lower or "excellent" in scalability_lower or "unlimited" in scalability_lower:
                return 1.0
            else:
                return 0.6
        else:  # LARGE scale
            if "excellent" in scalability_lower or "unlimited" in scalability_lower:
                return 1.0
            elif "good" in scalability_lower:
                return 0.7
            else:
                return 0.4
    
    def _calculate_performance_score(self, option: OptionData) -> float:
        """Calculate performance score based on ecosystem and characteristics."""
        score = 0.0
        
        # Ecosystem size contributes to performance (more tools, optimizations)
        ecosystem_scores = {"small": 0.5, "medium": 0.7, "large": 1.0}
        score += ecosystem_scores.get(option.ecosystem_size, 0.7)
        
        return score
    
    def _get_fit_reasons(self, option: OptionData, constraints: UserConstraints) -> List[str]:
        """Get reasons why an option fits the constraints."""
        reasons = []
        
        # Budget reasons
        if constraints.budget_level == BudgetLevel.LOW:
            if "free" in option.pricing_model.lower() or "open source" in option.pricing_model.lower():
                reasons.append("No licensing costs fit low budget")
        
        # Ease of use reasons
        if constraints.priorities.get("ease_of_use", 3) >= 4 and option.ease_of_use >= 4:
            reasons.append("High ease of use matches your priority")
        
        # Team expertise reasons
        if constraints.team_expertise == ExpertiseLevel.BEGINNER and option.ease_of_use >= 4:
            reasons.append("Beginner-friendly for your team level")
        
        # Scale reasons
        if constraints.expected_scale == Scale.LARGE:
            if "unlimited" in option.scalability.lower() or "excellent" in option.scalability.lower():
                reasons.append("Excellent scalability for large projects")
        
        return reasons
    
    def _generate_primary_recommendation(self, scored_options: List[Dict], 
                                       constraints: UserConstraints) -> Recommendation:
        """Generate the primary recommendation."""
        if not scored_options:
            raise ValueError("No options to recommend")
        
        best_option = scored_options[0]
        option = best_option["option"]
        
        # Generate explanation
        explanation = f"Based on your constraints, {option.name} is the best fit because it "
        
        fit_reasons = best_option["fit_reasons"]
        if fit_reasons:
            explanation += ", ".join(fit_reasons[:2]).lower()
        else:
            explanation += f"scores highest ({best_option['score']:.1f}/5.0) across your priorities"
        
        # Generate conditions
        conditions = self._generate_conditions_for_option(option, constraints)
        
        # Generate alternatives
        alternatives = {}
        for scored_option in scored_options[1:3]:  # Top 2 alternatives
            alt_option = scored_option["option"]
            alt_condition = self._generate_alternative_condition(alt_option, option, constraints)
            alternatives[alt_option.name] = alt_condition
        
        return Recommendation(
            option_name=option.name,
            explanation=explanation,
            conditions=conditions,
            alternatives=alternatives,
            confidence_score=min(1.0, best_option["score"] / 5.0)
        )
    
    def _generate_alternative_recommendations(self, scored_options: List[Dict],
                                           constraints: UserConstraints,
                                           primary_option_name: str) -> List[Recommendation]:
        """Generate alternative recommendations."""
        alternatives = []
        
        for scored_option in scored_options[1:3]:  # Skip primary, take next 2
            option = scored_option["option"]
            
            explanation = f"{option.name} could be better if "
            explanation += self._generate_alternative_explanation(option, constraints)
            
            conditions = self._generate_conditions_for_option(option, constraints)
            
            recommendation = Recommendation(
                option_name=option.name,
                explanation=explanation,
                conditions=conditions,
                alternatives={},  # Alternatives don't have sub-alternatives
                confidence_score=min(1.0, scored_option["score"] / 5.0)
            )
            
            alternatives.append(recommendation)
        
        return alternatives
    
    def _generate_conditions_for_option(self, option: OptionData, 
                                      constraints: UserConstraints) -> List[str]:
        """Generate conditions under which an option is recommended."""
        conditions = []
        
        # Budget conditions
        if constraints.budget_level == BudgetLevel.LOW:
            if "free" in option.pricing_model.lower():
                conditions.append("Budget is the primary constraint")
        
        # Expertise conditions
        if option.ease_of_use >= 4:
            conditions.append("Team prefers user-friendly solutions")
        elif option.ease_of_use <= 2:
            conditions.append("Team has expert-level technical skills")
        
        # Scale conditions
        if "unlimited" in option.scalability.lower():
            conditions.append("Project may scale to very large size")
        
        # Priority-based conditions
        if constraints.priorities.get("performance", 3) >= 4:
            conditions.append("Performance is a top priority")
        
        if constraints.priorities.get("ease_of_use", 3) >= 4:
            conditions.append("Ease of use is highly valued")
        
        # Default condition if none specific
        if not conditions:
            conditions.append("Your current constraints and priorities apply")
        
        return conditions
    
    def _generate_alternative_condition(self, alt_option: OptionData, 
                                      primary_option: OptionData,
                                      constraints: UserConstraints) -> str:
        """Generate condition for when alternative would be better."""
        # Compare key differences
        if alt_option.ease_of_use > primary_option.ease_of_use:
            return "ease of use becomes more important than other factors"
        
        if "free" in alt_option.pricing_model.lower() and "free" not in primary_option.pricing_model.lower():
            return "budget becomes extremely tight"
        
        ecosystem_order = {"small": 1, "medium": 2, "large": 3}
        if ecosystem_order.get(alt_option.ecosystem_size, 2) > ecosystem_order.get(primary_option.ecosystem_size, 2):
            return "you need extensive third-party integrations"
        
        return "your priorities or constraints change significantly"
    
    def _generate_alternative_explanation(self, option: OptionData, 
                                        constraints: UserConstraints) -> str:
        """Generate explanation for alternative recommendation."""
        explanations = []
        
        if option.ease_of_use >= 4:
            explanations.append("ease of use becomes your top priority")
        
        if "free" in option.pricing_model.lower():
            explanations.append("budget constraints become more severe")
        
        if option.ecosystem_size == "large":
            explanations.append("you need extensive ecosystem support")
        
        if not explanations:
            explanations.append("your priorities shift toward its strengths")
        
        return " or ".join(explanations)
    
    def _analyze_constraint_sensitivity(self, scored_options: List[Dict],
                                      constraints: UserConstraints) -> Dict[str, str]:
        """Analyze how changes in constraints would affect recommendations."""
        sensitivity = {}
        
        # Budget sensitivity
        if constraints.budget_level != BudgetLevel.LOW:
            free_options = [opt for opt in scored_options 
                          if "free" in opt["option"].pricing_model.lower()]
            if free_options:
                sensitivity["budget"] = f"If budget becomes tight, consider {free_options[0]['option'].name}"
        
        # Expertise sensitivity
        if constraints.team_expertise != ExpertiseLevel.BEGINNER:
            easy_options = [opt for opt in scored_options if opt["option"].ease_of_use >= 4]
            if easy_options and easy_options[0]["option"].name != scored_options[0]["option"].name:
                sensitivity["team_expertise"] = f"If team expertise decreases, {easy_options[0]['option'].name} becomes better"
        
        # Scale sensitivity
        if constraints.expected_scale != Scale.LARGE:
            scalable_options = [opt for opt in scored_options 
                              if "unlimited" in opt["option"].scalability.lower()]
            if scalable_options and scalable_options[0]["option"].name != scored_options[0]["option"].name:
                sensitivity["scale"] = f"If scale requirements increase, consider {scalable_options[0]['option'].name}"
        
        return sensitivity