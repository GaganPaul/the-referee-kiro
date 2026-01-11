"""
AI Engine for enhanced analysis and recommendations.
Supports multiple AI providers for intelligent tech stack comparison.
"""
import os
import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum
import openai
from anthropic import Anthropic
from groq import Groq

from models import OptionData, UserConstraints, BudgetLevel, Scale, ExpertiseLevel


class AIProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"


@dataclass
class AIConfig:
    """Configuration for AI providers."""
    provider: AIProvider
    api_key: str
    model: str
    max_tokens: int = 2000
    temperature: float = 0.7


class AIEngine:
    """Enhanced AI engine for intelligent tech stack analysis."""
    
    def __init__(self, config: AIConfig):
        """Initialize AI engine with provider configuration."""
        self.config = config
        self.client = self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the AI client based on provider."""
        if self.config.provider == AIProvider.OPENAI:
            return openai.OpenAI(api_key=self.config.api_key)
        elif self.config.provider == AIProvider.ANTHROPIC:
            return Anthropic(api_key=self.config.api_key)
        elif self.config.provider == AIProvider.GROQ:
            return Groq(api_key=self.config.api_key)
        else:
            raise ValueError(f"Unsupported AI provider: {self.config.provider}")
    
    def generate_intelligent_comparison(self, options: List[OptionData], 
                                      constraints: UserConstraints) -> Dict[str, Any]:
        """
        Generate AI-powered comparison analysis.
        
        Args:
            options: List of technical options to compare
            constraints: User constraints and priorities
            
        Returns:
            Enhanced comparison with AI insights
        """
        prompt = self._build_comparison_prompt(options, constraints)
        
        try:
            response = self._call_ai_api(prompt)
            return self._parse_comparison_response(response)
        except Exception as e:
            # Fallback to basic analysis if AI fails
            return self._fallback_comparison(options, constraints)
    
    def generate_smart_recommendations(self, options: List[OptionData],
                                     constraints: UserConstraints) -> Dict[str, Any]:
        """
        Generate AI-powered recommendations with detailed reasoning.
        
        Args:
            options: List of technical options
            constraints: User constraints
            
        Returns:
            Smart recommendations with AI reasoning
        """
        prompt = self._build_recommendation_prompt(options, constraints)
        
        try:
            response = self._call_ai_api(prompt)
            return self._parse_recommendation_response(response)
        except Exception as e:
            return self._fallback_recommendations(options, constraints)
    
    def generate_tradeoff_insights(self, option_a: OptionData, option_b: OptionData,
                                 constraints: UserConstraints) -> Dict[str, Any]:
        """
        Generate AI-powered trade-off analysis with nuanced insights.
        
        Args:
            option_a: First option to compare
            option_b: Second option to compare
            constraints: User constraints for context
            
        Returns:
            Detailed trade-off analysis with AI insights
        """
        prompt = self._build_tradeoff_prompt(option_a, option_b, constraints)
        
        try:
            response = self._call_ai_api(prompt)
            return self._parse_tradeoff_response(response)
        except Exception as e:
            return self._fallback_tradeoff(option_a, option_b)
    
    def generate_contextual_insights(self, options: List[OptionData],
                                   constraints: UserConstraints,
                                   user_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate contextual insights based on user's specific situation.
        
        Args:
            options: List of technical options
            constraints: User constraints
            user_context: Additional context about user's project/situation
            
        Returns:
            Contextual insights and recommendations
        """
        prompt = self._build_context_prompt(options, constraints, user_context)
        
        try:
            response = self._call_ai_api(prompt)
            return self._parse_context_response(response)
        except Exception as e:
            return {"insights": ["AI analysis temporarily unavailable"], "recommendations": []}
    
    def _build_comparison_prompt(self, options: List[OptionData], 
                               constraints: UserConstraints) -> str:
        """Build prompt for comparison analysis."""
        options_data = []
        for option in options:
            options_data.append({
                "name": option.name,
                "category": option.category.value,
                "pricing": option.pricing_model,
                "scalability": option.scalability,
                "ease_of_use": option.ease_of_use,
                "ecosystem": option.ecosystem_size,
                "pros": option.pros,
                "cons": option.cons,
                "use_cases": option.typical_use_cases
            })
        
        constraints_data = {
            "budget": constraints.budget_level.value,
            "scale": constraints.expected_scale.value,
            "expertise": constraints.team_expertise.value,
            "priorities": constraints.priorities
        }
        
        prompt = f"""
You are an expert technical consultant helping developers choose the best technology stack.

TECHNICAL OPTIONS TO COMPARE:
{json.dumps(options_data, indent=2)}

USER CONSTRAINTS:
{json.dumps(constraints_data, indent=2)}

Please provide a comprehensive comparison analysis including:

1. **Key Differentiators**: What makes each option unique
2. **Constraint Alignment**: How well each option fits the user's constraints
3. **Hidden Considerations**: Important factors not immediately obvious
4. **Real-world Performance**: Practical considerations based on actual usage
5. **Future-proofing**: Long-term viability and evolution trends

Format your response as JSON with the following structure:
{{
    "key_differentiators": {{"option_name": "unique_aspects"}},
    "constraint_alignment": {{"option_name": "alignment_score_and_reasoning"}},
    "hidden_considerations": ["consideration1", "consideration2"],
    "performance_insights": {{"option_name": "real_world_performance_notes"}},
    "future_outlook": {{"option_name": "future_viability_assessment"}}
}}

Be specific, practical, and focus on actionable insights.
"""
        return prompt
    
    def _build_recommendation_prompt(self, options: List[OptionData],
                                   constraints: UserConstraints) -> str:
        """Build prompt for recommendation generation."""
        options_summary = []
        for option in options:
            options_summary.append(f"- {option.name}: {option.category.value}, "
                                 f"ease_of_use={option.ease_of_use}/5, "
                                 f"pricing={option.pricing_model}")
        
        prompt = f"""
You are a senior technical architect providing recommendations for technology selection.

OPTIONS BEING CONSIDERED:
{chr(10).join(options_summary)}

USER SITUATION:
- Budget Level: {constraints.budget_level.value}
- Project Scale: {constraints.expected_scale.value}
- Team Expertise: {constraints.team_expertise.value}
- Priorities: {constraints.priorities}

Provide intelligent recommendations with:

1. **Primary Recommendation**: Best overall choice with detailed reasoning
2. **Alternative Scenarios**: When other options would be better
3. **Risk Assessment**: Potential challenges with each option
4. **Implementation Strategy**: Practical next steps for chosen option
5. **Success Metrics**: How to measure if the choice is working

Format as JSON:
{{
    "primary_recommendation": {{
        "option": "option_name",
        "reasoning": "detailed_explanation",
        "confidence": "high/medium/low",
        "key_benefits": ["benefit1", "benefit2"]
    }},
    "alternative_scenarios": [
        {{
            "condition": "when_this_applies",
            "recommended_option": "option_name",
            "reasoning": "why_better_in_this_case"
        }}
    ],
    "risk_assessment": {{"option_name": "potential_risks"}},
    "implementation_strategy": {{"option_name": "practical_next_steps"}},
    "success_metrics": ["metric1", "metric2"]
}}

Focus on practical, actionable advice based on real-world experience.
"""
        return prompt
    
    def _build_tradeoff_prompt(self, option_a: OptionData, option_b: OptionData,
                             constraints: UserConstraints) -> str:
        """Build prompt for trade-off analysis."""
        prompt = f"""
You are analyzing trade-offs between two technical options for a development team.

OPTION A: {option_a.name}
- Category: {option_a.category.value}
- Pricing: {option_a.pricing_model}
- Ease of Use: {option_a.ease_of_use}/5
- Scalability: {option_a.scalability}
- Ecosystem: {option_a.ecosystem_size}
- Pros: {', '.join(option_a.pros)}
- Cons: {', '.join(option_a.cons)}

OPTION B: {option_b.name}
- Category: {option_b.category.value}
- Pricing: {option_b.pricing_model}
- Ease of Use: {option_b.ease_of_use}/5
- Scalability: {option_b.scalability}
- Ecosystem: {option_b.ecosystem_size}
- Pros: {', '.join(option_b.pros)}
- Cons: {', '.join(option_b.cons)}

USER CONTEXT:
- Budget: {constraints.budget_level.value}
- Scale: {constraints.expected_scale.value}
- Team: {constraints.team_expertise.value}
- Priorities: {constraints.priorities}

Provide nuanced trade-off analysis:

1. **Choosing {option_a.name} over {option_b.name}**:
   - What you GAIN (specific benefits)
   - What you SACRIFICE (specific costs/limitations)

2. **Choosing {option_b.name} over {option_a.name}**:
   - What you GAIN (specific benefits)
   - What you SACRIFICE (specific costs/limitations)

3. **Contextual Factors**: How user's constraints affect these trade-offs
4. **Long-term Implications**: How this choice impacts future decisions
5. **Switching Costs**: Difficulty of changing later

Format as JSON:
{{
    "choosing_a_over_b": {{
        "gains": ["specific_gain1", "specific_gain2"],
        "sacrifices": ["specific_sacrifice1", "specific_sacrifice2"]
    }},
    "choosing_b_over_a": {{
        "gains": ["specific_gain1", "specific_gain2"],
        "sacrifices": ["specific_sacrifice1", "specific_sacrifice2"]
    }},
    "contextual_factors": ["factor1", "factor2"],
    "long_term_implications": "impact_on_future_decisions",
    "switching_costs": {{"a_to_b": "difficulty_level", "b_to_a": "difficulty_level"}}
}}

Be specific and focus on practical implications.
"""
        return prompt
    
    def _build_context_prompt(self, options: List[OptionData],
                            constraints: UserConstraints,
                            user_context: Optional[str]) -> str:
        """Build prompt for contextual insights."""
        options_list = [f"- {opt.name} ({opt.category.value})" for opt in options]
        
        context_section = ""
        if user_context:
            context_section = f"\nADDITIONAL CONTEXT:\n{user_context}\n"
        
        prompt = f"""
You are providing strategic technology advice based on specific context.

OPTIONS UNDER CONSIDERATION:
{chr(10).join(options_list)}

USER CONSTRAINTS:
- Budget: {constraints.budget_level.value}
- Scale: {constraints.expected_scale.value}  
- Team: {constraints.team_expertise.value}
- Priorities: {constraints.priorities}
{context_section}
Generate contextual insights including:

1. **Strategic Insights**: High-level strategic considerations
2. **Tactical Recommendations**: Specific actionable steps
3. **Risk Mitigation**: How to minimize potential downsides
4. **Opportunity Identification**: Potential advantages to leverage
5. **Timeline Considerations**: How urgency affects decisions

Format as JSON:
{{
    "strategic_insights": ["insight1", "insight2"],
    "tactical_recommendations": ["action1", "action2"],
    "risk_mitigation": ["risk_and_mitigation1", "risk_and_mitigation2"],
    "opportunities": ["opportunity1", "opportunity2"],
    "timeline_impact": "how_urgency_affects_choice"
}}

Focus on actionable, context-specific advice.
"""
        return prompt
    
    def _call_ai_api(self, prompt: str) -> str:
        """Call the AI API based on configured provider."""
        if self.config.provider == AIProvider.OPENAI:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": "You are an expert technical consultant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            return response.choices[0].message.content
        
        elif self.config.provider == AIProvider.ANTHROPIC:
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        
        elif self.config.provider == AIProvider.GROQ:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": "You are an expert technical consultant helping developers choose the best technology stack."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                top_p=1,
                stream=False  # We'll use non-streaming for simplicity in analysis
            )
            return response.choices[0].message.content
        
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")
    
    def _parse_comparison_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response for comparison analysis."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Fallback parsing if JSON is malformed
            return {
                "key_differentiators": {"analysis": response[:500]},
                "constraint_alignment": {"general": "AI analysis available in raw format"},
                "hidden_considerations": ["See full AI response for details"],
                "performance_insights": {"general": "Detailed analysis provided"},
                "future_outlook": {"general": "Long-term considerations included"}
            }
    
    def _parse_recommendation_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response for recommendations."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "primary_recommendation": {
                    "option": "See AI analysis",
                    "reasoning": response[:300],
                    "confidence": "medium",
                    "key_benefits": ["Detailed analysis provided"]
                },
                "alternative_scenarios": [],
                "risk_assessment": {"general": "Risk analysis included in response"},
                "implementation_strategy": {"general": "Implementation guidance provided"},
                "success_metrics": ["Monitor performance", "Gather user feedback"]
            }
    
    def _parse_tradeoff_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response for trade-off analysis."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "choosing_a_over_b": {
                    "gains": ["See detailed AI analysis"],
                    "sacrifices": ["Trade-offs analyzed in detail"]
                },
                "choosing_b_over_a": {
                    "gains": ["Comprehensive comparison provided"],
                    "sacrifices": ["Full analysis available"]
                },
                "contextual_factors": ["Context-specific insights included"],
                "long_term_implications": response[:200],
                "switching_costs": {"a_to_b": "analyzed", "b_to_a": "analyzed"}
            }
    
    def _parse_context_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response for contextual insights."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "strategic_insights": [response[:200]],
                "tactical_recommendations": ["See full AI analysis"],
                "risk_mitigation": ["Risk analysis provided"],
                "opportunities": ["Opportunities identified"],
                "timeline_impact": "Timeline considerations included"
            }
    
    def _fallback_comparison(self, options: List[OptionData], 
                           constraints: UserConstraints) -> Dict[str, Any]:
        """Fallback comparison when AI is unavailable."""
        return {
            "key_differentiators": {opt.name: f"Ease of use: {opt.ease_of_use}/5" for opt in options},
            "constraint_alignment": {opt.name: "Basic alignment analysis" for opt in options},
            "hidden_considerations": ["AI analysis temporarily unavailable"],
            "performance_insights": {opt.name: "Standard performance expected" for opt in options},
            "future_outlook": {opt.name: "Stable technology choice" for opt in options}
        }
    
    def _fallback_recommendations(self, options: List[OptionData],
                                constraints: UserConstraints) -> Dict[str, Any]:
        """Fallback recommendations when AI is unavailable."""
        # Simple scoring fallback
        best_option = max(options, key=lambda x: x.ease_of_use)
        
        return {
            "primary_recommendation": {
                "option": best_option.name,
                "reasoning": f"Highest ease of use score ({best_option.ease_of_use}/5)",
                "confidence": "medium",
                "key_benefits": ["User-friendly", "Well-documented"]
            },
            "alternative_scenarios": [],
            "risk_assessment": {opt.name: "Standard risks apply" for opt in options},
            "implementation_strategy": {opt.name: "Follow standard implementation" for opt in options},
            "success_metrics": ["User adoption", "Performance metrics"]
        }
    
    def _fallback_tradeoff(self, option_a: OptionData, option_b: OptionData) -> Dict[str, Any]:
        """Fallback trade-off analysis when AI is unavailable."""
        return {
            "choosing_a_over_b": {
                "gains": [f"Ease of use: {option_a.ease_of_use}/5"],
                "sacrifices": ["Some trade-offs may apply"]
            },
            "choosing_b_over_a": {
                "gains": [f"Ease of use: {option_b.ease_of_use}/5"],
                "sacrifices": ["Some trade-offs may apply"]
            },
            "contextual_factors": ["Basic comparison available"],
            "long_term_implications": "Both options are viable long-term",
            "switching_costs": {"a_to_b": "moderate", "b_to_a": "moderate"}
        }


def create_ai_engine(provider: str, api_key: str, model: str = None) -> AIEngine:
    """
    Factory function to create AI engine with appropriate defaults.
    
    Args:
        provider: AI provider name ("openai", "anthropic", or "groq")
        api_key: API key for the provider
        model: Model name (uses defaults if not specified)
        
    Returns:
        Configured AIEngine instance
    """
    provider_enum = AIProvider(provider.lower())
    
    # Set default models
    if model is None:
        if provider_enum == AIProvider.OPENAI:
            model = "gpt-4-turbo-preview"
        elif provider_enum == AIProvider.ANTHROPIC:
            model = "claude-3-sonnet-20240229"
        elif provider_enum == AIProvider.GROQ:
            model = "meta-llama/llama-4-scout-17b-16e-instruct"
    
    config = AIConfig(
        provider=provider_enum,
        api_key=api_key,
        model=model,
        max_tokens=1024,  # Groq's max_completion_tokens
        temperature=0.7
    )
    
    return AIEngine(config)