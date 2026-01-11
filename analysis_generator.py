"""
Analysis generator for creating comparison tables and detailed analysis.
"""
from typing import List, Dict, Any
from models import OptionData, ComparisonTable, DetailedAnalysis
from knowledge_base import KnowledgeBase


class AnalysisGenerator:
    """Generates comparison tables and detailed analysis for technical options."""
    
    def __init__(self, knowledge_base: KnowledgeBase):
        """Initialize analysis generator with knowledge base."""
        self.knowledge_base = knowledge_base
    
    def generate_comparison_table(self, options: List[OptionData]) -> ComparisonTable:
        """
        Generate a structured comparison table for the given options.
        
        Args:
            options: List of OptionData objects to compare
            
        Returns:
            ComparisonTable with structured comparison data
        """
        if not options:
            return ComparisonTable(headers=[], rows=[], options=[])
        
        # Define table headers
        headers = [
            "Option",
            "Category", 
            "Pricing Model",
            "Scalability",
            "Ease of Use",
            "Ecosystem Size",
            "Data Freshness"
        ]
        
        # Generate rows
        rows = []
        option_names = []
        
        for option in options:
            freshness = self.knowledge_base.get_freshness_indicator(option.name)
            
            row = {
                "Option": option.name,
                "Category": option.category.value.replace('_', ' ').title(),
                "Pricing Model": option.pricing_model,
                "Scalability": option.scalability,
                "Ease of Use": f"{option.ease_of_use}/5",
                "Ecosystem Size": option.ecosystem_size.title(),
                "Data Freshness": freshness
            }
            
            rows.append(row)
            option_names.append(option.name)
        
        return ComparisonTable(
            headers=headers,
            rows=rows,
            options=option_names
        )
    
    def generate_detailed_analysis(self, options: List[OptionData]) -> DetailedAnalysis:
        """
        Generate detailed analysis for each option.
        
        Args:
            options: List of OptionData objects to analyze
            
        Returns:
            DetailedAnalysis with comprehensive option analysis
        """
        option_analyses = {}
        
        for option in options:
            analysis = {
                "overview": self._generate_overview(option),
                "strengths": option.pros,
                "weaknesses": option.cons,
                "use_cases": option.typical_use_cases,
                "technical_details": self._generate_technical_details(option),
                "suitability_analysis": self._generate_suitability_analysis(option)
            }
            
            option_analyses[option.name] = analysis
        
        return DetailedAnalysis(option_analyses=option_analyses)
    
    def _generate_overview(self, option: OptionData) -> str:
        """Generate a comprehensive overview for an option."""
        category_name = option.category.value.replace('_', ' ').title()
        
        overview = f"{option.name} is a {category_name.lower()} solution with "
        
        # Ease of use description
        if option.ease_of_use >= 4:
            ease_desc = "excellent ease of use"
        elif option.ease_of_use >= 3:
            ease_desc = "moderate ease of use"
        else:
            ease_desc = "a steeper learning curve"
        
        # Ecosystem description
        ecosystem_desc = f"a {option.ecosystem_size} ecosystem"
        
        overview += f"{ease_desc} and {ecosystem_desc}. "
        overview += f"It offers {option.scalability.lower()} scalability with {option.pricing_model.lower()}."
        
        return overview
    
    def _generate_technical_details(self, option: OptionData) -> Dict[str, Any]:
        """Generate technical details for an option."""
        return {
            "ease_of_use_score": option.ease_of_use,
            "ease_of_use_description": self._get_ease_of_use_description(option.ease_of_use),
            "ecosystem_maturity": option.ecosystem_size,
            "scalability_model": option.scalability,
            "pricing_structure": option.pricing_model,
            "category": option.category.value,
            "last_updated": option.last_updated.strftime("%Y-%m-%d")
        }
    
    def _get_ease_of_use_description(self, score: int) -> str:
        """Get description for ease of use score."""
        descriptions = {
            1: "Very difficult - requires extensive expertise",
            2: "Difficult - requires significant learning",
            3: "Moderate - manageable with some experience", 
            4: "Easy - user-friendly with good documentation",
            5: "Very easy - intuitive and well-designed"
        }
        return descriptions.get(score, "Unknown")
    
    def _generate_suitability_analysis(self, option: OptionData) -> Dict[str, str]:
        """Generate suitability analysis based on option characteristics."""
        suitability = {}
        
        # Budget suitability
        if "free" in option.pricing_model.lower() or "open source" in option.pricing_model.lower():
            suitability["budget"] = "Excellent for low budgets - minimal licensing costs"
        elif "pay-per-use" in option.pricing_model.lower():
            suitability["budget"] = "Good for variable budgets - costs scale with usage"
        else:
            suitability["budget"] = "Requires budget planning - fixed or complex pricing"
        
        # Team expertise suitability
        if option.ease_of_use >= 4:
            suitability["team_expertise"] = "Suitable for all team levels - beginner friendly"
        elif option.ease_of_use >= 3:
            suitability["team_expertise"] = "Best for intermediate+ teams - some learning required"
        else:
            suitability["team_expertise"] = "Requires expert teams - significant expertise needed"
        
        # Scale suitability
        if "unlimited" in option.scalability.lower() or "excellent" in option.scalability.lower():
            suitability["scale"] = "Excellent for large scale - handles growth well"
        elif "good" in option.scalability.lower() or "medium" in option.scalability.lower():
            suitability["scale"] = "Good for medium scale - adequate for most projects"
        else:
            suitability["scale"] = "Limited scale - best for smaller projects"
        
        return suitability