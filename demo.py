#!/usr/bin/env python3
"""
Demo script for The Referee - Technical Option Comparison Tool
Shows the tool's capabilities with different scenarios.
"""

import sys
from knowledge_base import KnowledgeBase
from comparison_engine import ComparisonEngine
from models import UserConstraints, BudgetLevel, Scale, ExpertiseLevel


def print_separator(title):
    """Print a formatted separator."""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)


def print_comparison_summary(result):
    """Print a summary of comparison results."""
    print(f"\n📊 Comparison Summary:")
    print(f"   • Options compared: {len(result.comparison_table.options)}")
    print(f"   • Trade-offs analyzed: {len(result.tradeoff_analysis)}")
    print(f"   • Primary recommendation: {result.recommendations.primary_recommendation.option_name}")
    print(f"   • Confidence: {result.recommendations.primary_recommendation.confidence_score:.1%}")


def demo_cloud_storage_comparison():
    """Demo: Cloud storage comparison for a startup."""
    print_separator("DEMO 1: Cloud Storage for Startup")
    
    kb = KnowledgeBase()
    engine = ComparisonEngine(kb)
    
    # Scenario: Small startup, tight budget, beginner team
    options = ['AWS S3', 'Google Cloud Storage', 'Azure Blob Storage']
    constraints = UserConstraints(
        budget_level=BudgetLevel.LOW,
        expected_scale=Scale.SMALL,
        team_expertise=ExpertiseLevel.BEGINNER,
        priorities={
            'cost': 5,
            'performance': 2,
            'ease_of_use': 5,
            'scalability': 2
        }
    )
    
    print(f"📋 Scenario: Small startup choosing cloud storage")
    print(f"   • Budget: {constraints.budget_level.value}")
    print(f"   • Scale: {constraints.expected_scale.value}")
    print(f"   • Team: {constraints.team_expertise.value}")
    print(f"   • Top priorities: Cost & Ease of Use")
    
    result = engine.compare_options(options, constraints)
    print_comparison_summary(result)
    
    print(f"\n💡 Key Insight:")
    print(f"   {result.recommendations.primary_recommendation.explanation}")


def demo_database_comparison():
    """Demo: Database comparison for a data-heavy application."""
    print_separator("DEMO 2: Database for Data-Heavy App")
    
    kb = KnowledgeBase()
    engine = ComparisonEngine(kb)
    
    # Scenario: Medium company, good budget, expert team, performance critical
    options = ['PostgreSQL', 'MongoDB']
    constraints = UserConstraints(
        budget_level=BudgetLevel.MEDIUM,
        expected_scale=Scale.LARGE,
        team_expertise=ExpertiseLevel.EXPERT,
        priorities={
            'cost': 2,
            'performance': 5,
            'ease_of_use': 2,
            'scalability': 5
        }
    )
    
    print(f"📋 Scenario: Enterprise app needing high-performance database")
    print(f"   • Budget: {constraints.budget_level.value}")
    print(f"   • Scale: {constraints.expected_scale.value}")
    print(f"   • Team: {constraints.team_expertise.value}")
    print(f"   • Top priorities: Performance & Scalability")
    
    result = engine.compare_options(options, constraints)
    print_comparison_summary(result)
    
    print(f"\n💡 Key Insight:")
    print(f"   {result.recommendations.primary_recommendation.explanation}")
    
    # Show trade-off analysis
    if result.tradeoff_analysis:
        trade_off = result.tradeoff_analysis[0]
        print(f"\n⚖️ Key Trade-off ({trade_off.significance_score:.1%} impact):")
        print(f"   Choosing {trade_off.option_a}:")
        print(f"   ✅ Gains: {trade_off.gains_choosing_a[0]}")
        print(f"   ❌ Sacrifices: {trade_off.sacrifices_choosing_a[0]}")


def demo_framework_comparison():
    """Demo: Frontend framework comparison for rapid development."""
    print_separator("DEMO 3: Frontend Framework for MVP")
    
    kb = KnowledgeBase()
    engine = ComparisonEngine(kb)
    
    # Scenario: Startup MVP, balanced priorities, intermediate team
    options = ['React', 'Vue.js']
    constraints = UserConstraints(
        budget_level=BudgetLevel.LOW,
        expected_scale=Scale.MEDIUM,
        team_expertise=ExpertiseLevel.INTERMEDIATE,
        priorities={
            'cost': 4,
            'performance': 3,
            'ease_of_use': 4,
            'scalability': 3
        }
    )
    
    print(f"📋 Scenario: Building MVP with balanced requirements")
    print(f"   • Budget: {constraints.budget_level.value}")
    print(f"   • Scale: {constraints.expected_scale.value}")
    print(f"   • Team: {constraints.team_expertise.value}")
    print(f"   • Priorities: Balanced across all factors")
    
    result = engine.compare_options(options, constraints)
    print_comparison_summary(result)
    
    print(f"\n💡 Key Insight:")
    print(f"   {result.recommendations.primary_recommendation.explanation}")
    
    # Show alternatives
    primary = result.recommendations.primary_recommendation
    if primary.alternatives:
        alt_option, alt_condition = list(primary.alternatives.items())[0]
        print(f"\n🔄 Alternative Scenario:")
        print(f"   Consider {alt_option} if {alt_condition}")


def show_available_options():
    """Show all available options in the knowledge base."""
    print_separator("AVAILABLE OPTIONS")
    
    kb = KnowledgeBase()
    categories = kb.get_supported_categories()
    
    for category in categories:
        category_name = category.replace('_', ' ').title()
        print(f"\n📁 {category_name}:")
        
        # Get options for this category (simplified approach)
        all_options = kb.get_all_options()
        category_options = [opt for opt in all_options if opt.category.value == category]
        
        for option in category_options:
            print(f"   • {option.name} - {option.pricing_model}")


def main():
    """Run all demos."""
    print("🎯 THE REFEREE - Technical Option Comparison Tool")
    print("   Helping you make informed technical decisions with trade-off analysis")
    
    try:
        show_available_options()
        demo_cloud_storage_comparison()
        demo_database_comparison()
        demo_framework_comparison()
        
        print_separator("DEMO COMPLETE")
        print("🎉 All demos completed successfully!")
        print("\n💻 To try the interactive web interface:")
        print("   streamlit run app.py")
        print("\n🧪 To run tests:")
        print("   python -m pytest -v")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()