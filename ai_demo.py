"""
Demo script to test AI-enhanced comparison capabilities.
"""
from models import UserConstraints, BudgetLevel, Scale, ExpertiseLevel
from knowledge_base import KnowledgeBase
from comparison_engine import ComparisonEngine


def main():
    """Run AI-enhanced comparison demo."""
    print("🤖 The Referee - AI-Enhanced Demo")
    print("=" * 50)
    
    # Initialize components
    kb = KnowledgeBase()
    
    # Test with your Groq API key
    api_key = input("Enter your Groq API key: ").strip()
    
    if not api_key:
        print("❌ API key is required for AI demo")
        return
    
    try:
        # Create AI-enhanced engine
        print("🔧 Initializing AI engine...")
        engine = ComparisonEngine.create_with_ai(kb, "groq", api_key)
        print("✅ AI engine initialized successfully!")
        
        # Define test scenario
        options = ["AWS S3", "Google Cloud Storage"]
        constraints = UserConstraints(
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
        
        user_context = "Building a simple photo sharing app for a startup with 3 junior developers. Need to store user photos and serve them quickly. Budget is very tight."
        
        print(f"\n📊 Comparing: {', '.join(options)}")
        print(f"💰 Budget: {constraints.budget_level.value}")
        print(f"📈 Scale: {constraints.expected_scale.value}")
        print(f"👥 Team: {constraints.team_expertise.value}")
        print(f"🎯 Context: {user_context}")
        
        # Run AI-enhanced comparison
        print("\n🔍 Running AI-enhanced analysis...")
        result = engine.compare_options_with_ai(options, constraints, user_context)
        
        # Display results
        print("\n" + "=" * 50)
        print("📊 COMPARISON RESULTS")
        print("=" * 50)
        
        # AI Recommendations
        if result.get("enhanced_recommendations"):
            print("\n🤖 AI-ENHANCED RECOMMENDATIONS:")
            primary = result["enhanced_recommendations"][0]
            print(f"🎯 Primary: {primary.option_name}")
            print(f"📝 Reasoning: {primary.reasoning}")
            print(f"🎚️ Confidence: {primary.confidence}")
            
            if primary.key_benefits:
                print("✅ Key Benefits:")
                for benefit in primary.key_benefits:
                    print(f"   • {benefit}")
        
        # Smart Trade-offs
        if result.get("smart_tradeoffs"):
            print("\n⚖️ SMART TRADE-OFFS:")
            for tradeoff in result["smart_tradeoffs"][:2]:
                print(f"\n🔄 {tradeoff.option_a} vs {tradeoff.option_b}")
                print(f"📊 Significance: {tradeoff.significance_score:.2f}")
                
                if tradeoff.choosing_a_gains:
                    print(f"✅ Choosing {tradeoff.option_a} gains:")
                    for gain in tradeoff.choosing_a_gains[:2]:
                        print(f"   • {gain}")
                
                if tradeoff.choosing_a_sacrifices:
                    print(f"❌ Choosing {tradeoff.option_a} sacrifices:")
                    for sacrifice in tradeoff.choosing_a_sacrifices[:2]:
                        print(f"   • {sacrifice}")
        
        # AI Insights
        if result.get("comparison_insights"):
            insights = result["comparison_insights"]
            print("\n🔍 AI INSIGHTS:")
            
            if insights.get("hidden_considerations"):
                print("💡 Hidden Considerations:")
                for consideration in insights["hidden_considerations"][:3]:
                    print(f"   • {consideration}")
        
        # Contextual Advice
        if result.get("contextual_advice"):
            advice = result["contextual_advice"]
            print("\n🎯 CONTEXTUAL ADVICE:")
            
            if advice.get("strategic_insights"):
                print("🎯 Strategic Insights:")
                for insight in advice["strategic_insights"][:2]:
                    print(f"   • {insight}")
            
            if advice.get("tactical_recommendations"):
                print("⚡ Tactical Recommendations:")
                for rec in advice["tactical_recommendations"][:2]:
                    print(f"   • {rec}")
        
        print("\n✅ Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("\nFalling back to basic comparison...")
        
        # Fallback to basic engine
        basic_engine = ComparisonEngine(kb)
        try:
            basic_result = basic_engine.compare_options(options, constraints)
            print("📊 Basic comparison completed successfully!")
            
            if basic_result.recommendations:
                print(f"💡 Basic recommendation: {basic_result.recommendations.primary_recommendation.option_name}")
                print(f"📝 Reasoning: {basic_result.recommendations.primary_recommendation.explanation}")
        
        except Exception as basic_error:
            print(f"❌ Basic comparison also failed: {str(basic_error)}")


if __name__ == "__main__":
    main()