"""
AI-Enhanced Recommendation Engine for intelligent tech stack recommendations.
"""
from typing import List, Dict, Optional
from models import (
    OptionData, UserConstraints, EnhancedRecommendation, AIInsights,
    BudgetLevel, Scale, ExpertiseLevel
)
from ai_engine import AIEngine
from recommendation_engine import RecommendationEngine


class AIRecommendationEngine(RecommendationEngine):
    """Enhanced recommendation engine with AI capabilities."""
    
    def __init__(self, ai_engine: Optional[AIEngine] = None):
        """Initialize AI-enhanced recommendation engine."""
        super().__init__()
        self.ai_engine = ai_engine
        self.use_ai = ai_engine is not None
    
    def generate_enhanced_recommendations(self, options: List[OptionData], 
                                        constraints: UserConstraints,
                                        user_context: Optional[str] = None) -> List[EnhancedRecommendation]:
        """
        Generate AI-enhanced recommendations with detailed insights.
        
        Args:
            options: List of options to evaluate
            constraints: User constraints and priorities
            user_context: Additional context about user's project
            
        Returns:
            List of EnhancedRecommendation with AI insights
        """
        # Get base recommendations
        base_result = self.generate_recommendations(options, constraints)
        
        enhanced_recommendations = []
        
        if self.use_ai:
            try:
                # Get AI-powered insights
                ai_comparison = self.ai_engine.generate_intelligent_comparison(options, constraints)
                ai_recommendations = self.ai_engine.generate_smart_recommendations(options, constraints)
                ai_context = self.ai_engine.generate_contextual_insights(options, constraints, user_context)
                
                # Create AI insights object
                ai_insights = AIInsights(
                    key_differentiators=ai_comparison.get("key_differentiators", {}),
                    hidden_considerations=ai_comparison.get("hidden_considerations", []),
                    performance_insights=ai_comparison.get("performance_insights", {}),
                    future_outlook=ai_comparison.get("future_outlook", {}),
                    strategic_insights=ai_context.get("strategic_insights", []),
                    risk_assessment=ai_recommendations.get("risk_assessment", {})
                )
                
                # Create enhanced primary recommendation
                primary_ai = ai_recommendations.get("primary_recommendation", {})
                primary_enhanced = EnhancedRecommendation(
                    option_name=primary_ai.get("option", base_result.primary_recommendation.option_name),
                    reasoning=primary_ai.get("reasoning", base_result.primary_recommendation.explanation),
                    confidence=primary_ai.get("confidence", "medium"),
                    key_benefits=primary_ai.get("key_benefits", []),
                    alternative_scenarios=ai_recommendations.get("alternative_scenarios", []),
                    implementation_strategy=ai_recommendations.get("implementation_strategy", {}).get(
                        primary_ai.get("option", ""), "Follow standard implementation approach"
                    ),
                    success_metrics=ai_recommendations.get("success_metrics", []),
                    ai_insights=ai_insights
                )
                enhanced_recommendations.append(primary_enhanced)
                
                # Create enhanced alternative recommendations
                for alt_scenario in ai_recommendations.get("alternative_scenarios", [])[:2]:
                    alt_option = alt_scenario.get("recommended_option", "")
                    if alt_option and alt_option != primary_enhanced.option_name:
                        alt_enhanced = EnhancedRecommendation(
                            option_name=alt_option,
                            reasoning=alt_scenario.get("reasoning", "Alternative choice under specific conditions"),
                            confidence="medium",
                            key_benefits=self._extract_benefits_for_option(alt_option, options),
                            alternative_scenarios=[],
                            implementation_strategy=ai_recommendations.get("implementation_strategy", {}).get(
                                alt_option, "Standard implementation approach"
                            ),
                            success_metrics=ai_recommendations.get("success_metrics", []),
                            ai_insights=ai_insights
                        )
                        enhanced_recommendations.append(alt_enhanced)
                
            except Exception as e:
                print(f"AI enhancement failed, falling back to base recommendations: {e}")
                # Fallback to base recommendations
                enhanced_recommendations = self._convert_base_to_enhanced(base_result, options)
        else:
            # No AI available, convert base recommendations
            enhanced_recommendations = self._convert_base_to_enhanced(base_result, options)
        
        return enhanced_recommendations
    
    def generate_smart_comparison_insights(self, options: List[OptionData],
                                         constraints: UserConstraints) -> Dict[str, any]:
        """
        Generate AI-powered comparison insights.
        
        Args:
            options: List of options to compare
            constraints: User constraints
            
        Returns:
            Dictionary with smart comparison insights
        """
        if not self.use_ai:
            return self._generate_basic_insights(options, constraints)
        
        try:
            ai_comparison = self.ai_engine.generate_intelligent_comparison(options, constraints)
            
            return {
                "key_differentiators": ai_comparison.get("key_differentiators", {}),
                "constraint_alignment": ai_comparison.get("constraint_alignment", {}),
                "hidden_considerations": ai_comparison.get("hidden_considerations", []),
                "performance_insights": ai_comparison.get("performance_insights", {}),
                "future_outlook": ai_comparison.get("future_outlook", {}),
                "ai_powered": True
            }
        except Exception as e:
            print(f"AI comparison failed: {e}")
            return self._generate_basic_insights(options, constraints)
    
    def generate_contextual_advice(self, options: List[OptionData],
                                 constraints: UserConstraints,
                                 user_context: str) -> Dict[str, any]:
        """
        Generate contextual advice based on user's specific situation.
        
        Args:
            options: List of options being considered
            constraints: User constraints
            user_context: Specific context about user's project/situation
            
        Returns:
            Contextual advice and insights
        """
        if not self.use_ai or not user_context:
            return {
                "strategic_insights": ["Consider your specific project requirements"],
                "tactical_recommendations": ["Evaluate each option against your constraints"],
                "risk_mitigation": ["Plan for potential challenges"],
                "opportunities": ["Look for synergies with existing tools"],
                "timeline_impact": "Consider implementation timeline in your decision"
            }
        
        try:
            context_insights = self.ai_engine.generate_contextual_insights(
                options, constraints, user_context
            )
            return context_insights
        except Exception as e:
            print(f"Contextual analysis failed: {e}")
            return {
                "strategic_insights": ["AI analysis temporarily unavailable"],
                "tactical_recommendations": ["Use standard evaluation criteria"],
                "risk_mitigation": ["Consider common implementation risks"],
                "opportunities": ["Evaluate integration possibilities"],
                "timeline_impact": "Factor in learning curve and implementation time"
            }
    
    def _extract_benefits_for_option(self, option_name: str, options: List[OptionData]) -> List[str]:
        """Extract key benefits for a specific option."""
        for option in options:
            if option.name == option_name:
                benefits = []
                if option.ease_of_use >= 4:
                    benefits.append("High ease of use")
                if "free" in option.pricing_model.lower():
                    benefits.append("Cost-effective")
                if option.ecosystem_size == "large":
                    benefits.append("Rich ecosystem")
                if "excellent" in option.scalability.lower():
                    benefits.append("Excellent scalability")
                
                # Add top pros
                benefits.extend(option.pros[:2])
                return benefits[:4]  # Limit to 4 benefits
        
        return ["Suitable for specific use cases"]
    
    def _convert_base_to_enhanced(self, base_result, options: List[OptionData]) -> List[EnhancedRecommendation]:
        """Convert base recommendations to enhanced format."""
        enhanced_recommendations = []
        
        # Convert primary recommendation
        primary = base_result.primary_recommendation
        primary_enhanced = EnhancedRecommendation(
            option_name=primary.option_name,
            reasoning=primary.explanation,
            confidence="medium",
            key_benefits=self._extract_benefits_for_option(primary.option_name, options),
            alternative_scenarios=[
                {"condition": cond, "recommended_option": alt, "reasoning": reason}
                for alt, reason in primary.alternatives.items()
                for cond in ["When conditions change"]
            ],
            implementation_strategy="Follow standard implementation practices",
            success_metrics=["Monitor performance", "Track user satisfaction", "Measure adoption"],
            ai_insights=None
        )
        enhanced_recommendations.append(primary_enhanced)
        
        # Convert alternative recommendations
        for alt_rec in base_result.alternative_recommendations[:2]:
            alt_enhanced = EnhancedRecommendation(
                option_name=alt_rec.option_name,
                reasoning=alt_rec.explanation,
                confidence="medium",
                key_benefits=self._extract_benefits_for_option(alt_rec.option_name, options),
                alternative_scenarios=[],
                implementation_strategy="Standard implementation approach",
                success_metrics=["Monitor performance", "Gather feedback"],
                ai_insights=None
            )
            enhanced_recommendations.append(alt_enhanced)
        
        return enhanced_recommendations
    
    def _generate_basic_insights(self, options: List[OptionData], 
                               constraints: UserConstraints) -> Dict[str, any]:
        """Generate basic insights when AI is not available."""
        insights = {
            "key_differentiators": {},
            "constraint_alignment": {},
            "hidden_considerations": [
                "Consider long-term maintenance costs",
                "Evaluate team learning curve",
                "Assess integration complexity"
            ],
            "performance_insights": {},
            "future_outlook": {},
            "ai_powered": False
        }
        
        for option in options:
            insights["key_differentiators"][option.name] = f"Ease of use: {option.ease_of_use}/5, Ecosystem: {option.ecosystem_size}"
            insights["constraint_alignment"][option.name] = self._assess_basic_alignment(option, constraints)
            insights["performance_insights"][option.name] = "Standard performance expected"
            insights["future_outlook"][option.name] = "Stable technology choice"
        
        return insights
    
    def _assess_basic_alignment(self, option: OptionData, constraints: UserConstraints) -> str:
        """Assess basic alignment between option and constraints."""
        alignment_factors = []
        
        # Budget alignment
        if constraints.budget_level == BudgetLevel.LOW and "free" in option.pricing_model.lower():
            alignment_factors.append("budget-friendly")
        
        # Expertise alignment
        if constraints.team_expertise == ExpertiseLevel.BEGINNER and option.ease_of_use >= 4:
            alignment_factors.append("beginner-friendly")
        
        # Scale alignment
        if constraints.expected_scale == Scale.LARGE and "excellent" in option.scalability.lower():
            alignment_factors.append("highly scalable")
        
        if alignment_factors:
            return f"Good fit: {', '.join(alignment_factors)}"
        else:
            return "Moderate alignment with constraints"