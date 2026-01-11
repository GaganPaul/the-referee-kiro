"""
The Referee - Technical Option Comparison Tool
A Streamlit application for comparing technical options with trade-off analysis.
Enhanced with AI capabilities for intelligent recommendations.
"""
import streamlit as st
import pandas as pd
from typing import List, Dict, Optional

# Set page config first, before any other Streamlit commands
st.set_page_config(
    page_title="The Referee - AI-Enhanced Technical Comparison Tool",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from models import UserConstraints, BudgetLevel, Scale, ExpertiseLevel, Category
from knowledge_base import KnowledgeBase
from comparison_engine import ComparisonEngine


def main():
    """Main application entry point."""
    st.title("⚖️ The Referee")
    st.subheader("AI-Enhanced Technical Option Comparison with Trade-off Analysis")
    
    # Initialize session state
    if 'comparison_result' not in st.session_state:
        st.session_state.comparison_result = None
    if 'selected_options' not in st.session_state:
        st.session_state.selected_options = []
    if 'user_constraints' not in st.session_state:
        st.session_state.user_constraints = None
    if 'ai_enabled' not in st.session_state:
        st.session_state.ai_enabled = False
    if 'comparison_engine' not in st.session_state:
        st.session_state.comparison_engine = None
    
    # Initialize knowledge base
    kb = KnowledgeBase()
    
    # AI Configuration in sidebar
    with st.sidebar:
        st.title("🤖 AI Configuration")
        
        st.info("💡 **Get your free Groq API key:**\n1. Visit [console.groq.com](https://console.groq.com)\n2. Sign up for free\n3. Generate an API key\n4. Paste it below")
        
        enable_ai = st.checkbox("Enable AI-Enhanced Analysis", value=st.session_state.ai_enabled, key="enable_ai_checkbox")
        
        if enable_ai:
            api_key = st.text_input(
                "Groq API Key", 
                type="password",
                placeholder="Enter your Groq API key (get one free at console.groq.com)",
                help="Enter your Groq API key for AI-enhanced analysis",
                key="groq_api_key_input"
            )
            
            model_choice = st.selectbox(
                "AI Model",
                ["meta-llama/llama-4-scout-17b-16e-instruct", "mixtral-8x7b-32768", "llama3-70b-8192"],
                index=0,
                key="ai_model_selectbox"
            )
            
            if api_key and st.button("Initialize AI Engine", key="init_ai_button"):
                try:
                    engine = ComparisonEngine.create_with_ai(kb, "groq", api_key, model_choice)
                    st.session_state.comparison_engine = engine
                    st.session_state.ai_enabled = True
                    st.success("✅ AI Engine initialized successfully!")
                except Exception as e:
                    st.error(f"❌ Failed to initialize AI: {str(e)}")
                    st.session_state.ai_enabled = False
        else:
            st.session_state.ai_enabled = False
            st.session_state.comparison_engine = ComparisonEngine(kb)
    
    # Initialize comparison engine if not already done
    if st.session_state.comparison_engine is None:
        st.session_state.comparison_engine = ComparisonEngine(kb)
    
    # Main navigation
    st.sidebar.title("Navigation")
    step = st.sidebar.radio(
        "Choose a step:",
        ["1. Select Options", "2. Define Constraints", "3. View Results"],
        index=0,
        key="navigation_radio"
    )
    
    if step == "1. Select Options":
        render_option_selection(kb)
    elif step == "2. Define Constraints":
        render_constraint_definition()
    elif step == "3. View Results":
        render_results(st.session_state.comparison_engine)


def render_option_selection(kb: KnowledgeBase):
    """Render the option selection interface."""
    st.header("Step 1: Select Technical Options to Compare")
    
    # Get available options
    all_options = kb.get_all_option_names()
    categories = kb.get_supported_categories()
    
    # Category filter
    selected_category = st.selectbox(
        "Filter by category (optional):",
        ["All Categories"] + categories,
        index=0
    )
    
    # Filter options by category if selected
    if selected_category != "All Categories":
        category_enum = Category(selected_category)
        filtered_options = [opt.name for opt in kb.get_options_by_category(category_enum)]
    else:
        filtered_options = all_options
    
    # Option selection
    st.subheader("Available Options:")
    selected_options = st.multiselect(
        "Select 2 or more options to compare:",
        filtered_options,
        default=st.session_state.selected_options,
        help="Choose at least 2 technical options for comparison"
    )
    
    # Validation
    if len(selected_options) < 2:
        st.warning("⚠️ Please select at least 2 options to compare.")
        st.session_state.selected_options = selected_options
        return
    
    # Display selected options with details
    if selected_options:
        st.session_state.selected_options = selected_options
        st.success(f"✅ Selected {len(selected_options)} options for comparison")
        
        # Show option details
        st.subheader("Selected Options Overview:")
        for option_name in selected_options:
            option_data = kb.get_option_data(option_name)
            if option_data:
                with st.expander(f"{option_name} - {option_data.category.value}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Ease of Use:** {option_data.ease_of_use}/5")
                        st.write(f"**Ecosystem Size:** {option_data.ecosystem_size}")
                        st.write(f"**Pricing Model:** {option_data.pricing_model}")
                    with col2:
                        st.write(f"**Scalability:** {option_data.scalability}")
                        freshness = kb.get_freshness_indicator(option_name)
                        st.write(f"**Data Freshness:** {freshness}")
        
        st.info("👉 Proceed to Step 2 to define your constraints and priorities.")


def render_constraint_definition():
    """Render the constraint definition interface."""
    st.header("Step 2: Define Your Constraints and Priorities")
    
    if not st.session_state.selected_options or len(st.session_state.selected_options) < 2:
        st.warning("⚠️ Please select options in Step 1 first.")
        return
    
    st.write(f"Comparing: {', '.join(st.session_state.selected_options)}")
    
    # Constraint inputs
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Project Constraints")
        
        budget_level = st.selectbox(
            "Budget Level:",
            ["low", "medium", "high"],
            index=0,
            help="Your available budget for this project"
        )
        
        expected_scale = st.selectbox(
            "Expected Scale:",
            ["small", "medium", "large"],
            index=1,
            help="Expected size/scale of your project"
        )
        
        team_expertise = st.selectbox(
            "Team Expertise Level:",
            ["beginner", "intermediate", "expert"],
            index=1,
            help="Your team's technical expertise level"
        )
    
    with col2:
        st.subheader("Priority Weights (1-5 scale)")
        st.write("Rate the importance of each factor:")
        
        cost_priority = st.slider(
            "Cost Efficiency:",
            min_value=1, max_value=5, value=4,
            help="How important is cost efficiency?"
        )
        
        performance_priority = st.slider(
            "Performance:",
            min_value=1, max_value=5, value=3,
            help="How important is performance?"
        )
        
        ease_of_use_priority = st.slider(
            "Ease of Use:",
            min_value=1, max_value=5, value=3,
            help="How important is ease of use?"
        )
        
        scalability_priority = st.slider(
            "Scalability:",
            min_value=1, max_value=5, value=3,
            help="How important is scalability?"
        )
    
    # Create constraints object
    try:
        constraints = UserConstraints(
            budget_level=BudgetLevel(budget_level),
            expected_scale=Scale(expected_scale),
            team_expertise=ExpertiseLevel(team_expertise),
            priorities={
                "cost": cost_priority,
                "performance": performance_priority,
                "ease_of_use": ease_of_use_priority,
                "scalability": scalability_priority
            }
        )
        
        st.session_state.user_constraints = constraints
        st.success("✅ Constraints defined successfully!")
        st.info("👉 Proceed to Step 3 to view the comparison results.")
        
    except ValueError as e:
        st.error(f"❌ Error in constraints: {e}")


def render_results(engine: ComparisonEngine):
    """Render the comparison results interface."""
    st.header("Step 3: Comparison Results")
    
    if not st.session_state.selected_options or not st.session_state.user_constraints:
        st.warning("⚠️ Please complete Steps 1 and 2 first.")
        return
    
    # Generate comparison if not already done
    if st.session_state.comparison_result is None:
        with st.spinner("Generating comparison analysis..."):
            try:
                result = engine.compare_options(
                    st.session_state.selected_options,
                    st.session_state.user_constraints
                )
                st.session_state.comparison_result = result
            except Exception as e:
                st.error(f"❌ Error generating comparison: {e}")
                return
    
    result = st.session_state.comparison_result
    
    # Display results in tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Comparison Table", 
        "⚖️ Trade-off Analysis", 
        "🎯 Recommendations", 
        "📋 Detailed Analysis"
    ])
    
    with tab1:
        render_comparison_table(result.comparison_table)
    
    with tab2:
        render_tradeoff_analysis(result.tradeoff_analysis)
    
    with tab3:
        render_recommendations(result.recommendations)
    
    with tab4:
        render_detailed_analysis(result.detailed_analysis)
    
    # Export functionality
    st.subheader("Export Results")
    if st.button("📥 Export Comparison Report"):
        # This would be implemented in a real application
        st.info("Export functionality would be implemented here")


def render_comparison_table(comparison_table):
    """Render the comparison table."""
    st.subheader("Comparison Overview")
    
    if comparison_table and comparison_table.rows:
        df = pd.DataFrame(comparison_table.rows)
        
        # Style the dataframe for better readability
        st.write("Quick comparison of key characteristics:")
        st.dataframe(
            df, 
            use_container_width=True,
            hide_index=True
        )
        
        # Add some helpful context
        st.write("")
        st.info("💡 **How to read this table:** Higher ease of use scores (closer to 5) mean more beginner-friendly. "
                "Larger ecosystems typically offer more integrations and community support.")
    else:
        st.warning("No comparison data available")


def render_tradeoff_analysis(tradeoff_analyses):
    """Render trade-off analysis."""
    st.subheader("Trade-off Analysis")
    
    if not tradeoff_analyses:
        st.warning("No trade-off analysis available")
        return
    
    st.write("Understanding what you gain and sacrifice when choosing between options:")
    st.write("")
    
    for i, analysis in enumerate(tradeoff_analyses):
        # Create a more prominent display for significant trade-offs
        significance_level = "🔥 High" if analysis.significance_score >= 0.7 else "⚡ Medium" if analysis.significance_score >= 0.4 else "💡 Low"
        
        with st.expander(f"{analysis.option_a} vs {analysis.option_b} ({significance_level} Impact)"):
            # Add significance explanation
            st.write(f"**Impact Level:** {significance_level} ({analysis.significance_score:.1%})")
            st.write("")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**✅ Choosing {analysis.option_a} gives you:**")
                for gain in analysis.gains_choosing_a:
                    st.write(f"• {gain}")
            
            with col2:
                st.write(f"**❌ Choosing {analysis.option_a} means sacrificing:**")
                for sacrifice in analysis.sacrifices_choosing_a:
                    st.write(f"• {sacrifice}")
            
            # Add a summary
            st.write("")
            if analysis.significance_score >= 0.7:
                st.info(f"💡 **Key Insight:** This is a significant trade-off that could strongly impact your project success.")
            elif analysis.significance_score >= 0.4:
                st.info(f"💡 **Key Insight:** This trade-off has moderate impact and should be considered in your decision.")
            else:
                st.info(f"💡 **Key Insight:** This trade-off has relatively low impact on your specific constraints.")


def render_recommendations(recommendations):
    """Render recommendations."""
    st.subheader("Conditional Recommendations")
    
    if not recommendations:
        st.warning("No recommendations available")
        return
    
    # Primary recommendation
    primary = recommendations.primary_recommendation
    st.success(f"🎯 **Primary Recommendation: {primary.option_name}**")
    st.write(primary.explanation)
    
    if primary.conditions:
        st.write("**This recommendation applies when:**")
        for condition in primary.conditions:
            st.write(f"• {condition}")
    
    if primary.alternatives:
        st.write("**Consider alternatives if:**")
        for alt_option, condition in primary.alternatives.items():
            st.write(f"• **{alt_option}**: {condition}")
    
    # Display confidence score
    st.write(f"**Confidence Score:** {primary.confidence_score:.1%}")
    
    # Alternative recommendations
    if recommendations.alternative_recommendations:
        st.subheader("Alternative Recommendations")
        for alt_rec in recommendations.alternative_recommendations:
            with st.expander(f"Alternative: {alt_rec.option_name}"):
                st.write(alt_rec.explanation)
                st.write(f"**Confidence:** {alt_rec.confidence_score:.1%}")
                
                if alt_rec.conditions:
                    st.write("**Best when:**")
                    for condition in alt_rec.conditions:
                        st.write(f"• {condition}")
    
    # Constraint sensitivity analysis
    if hasattr(recommendations, 'constraint_sensitivity') and recommendations.constraint_sensitivity:
        st.subheader("Sensitivity Analysis")
        st.write("How changes in your constraints would affect recommendations:")
        for constraint, impact in recommendations.constraint_sensitivity.items():
            st.write(f"• **{constraint.replace('_', ' ').title()}:** {impact}")


def render_detailed_analysis(detailed_analysis):
    """Render detailed analysis."""
    st.subheader("Detailed Analysis")
    
    if not detailed_analysis or not detailed_analysis.option_analyses:
        st.warning("No detailed analysis available")
        return
    
    for option_name, analysis_data in detailed_analysis.option_analyses.items():
        with st.expander(f"Detailed Analysis: {option_name}"):
            if isinstance(analysis_data, dict):
                # Overview section
                if "overview" in analysis_data:
                    st.write("**Overview:**")
                    st.write(analysis_data["overview"])
                    st.write("")
                
                # Strengths section
                if "strengths" in analysis_data and analysis_data["strengths"]:
                    st.write("**Strengths:**")
                    for strength in analysis_data["strengths"]:
                        st.write(f"✅ {strength}")
                    st.write("")
                
                # Weaknesses section
                if "weaknesses" in analysis_data and analysis_data["weaknesses"]:
                    st.write("**Weaknesses:**")
                    for weakness in analysis_data["weaknesses"]:
                        st.write(f"❌ {weakness}")
                    st.write("")
                
                # Use cases section
                if "use_cases" in analysis_data and analysis_data["use_cases"]:
                    st.write("**Typical Use Cases:**")
                    for use_case in analysis_data["use_cases"]:
                        st.write(f"• {use_case}")
                    st.write("")
                
                # Technical details section
                if "technical_details" in analysis_data and isinstance(analysis_data["technical_details"], dict):
                    st.write("**Technical Details:**")
                    tech_details = analysis_data["technical_details"]
                    
                    if "ease_of_use_score" in tech_details and "ease_of_use_description" in tech_details:
                        st.write(f"• **Ease of Use:** {tech_details['ease_of_use_score']}/5 - {tech_details['ease_of_use_description']}")
                    
                    if "ecosystem_maturity" in tech_details:
                        st.write(f"• **Ecosystem Maturity:** {tech_details['ecosystem_maturity'].title()}")
                    
                    if "scalability_model" in tech_details:
                        st.write(f"• **Scalability:** {tech_details['scalability_model']}")
                    
                    if "pricing_structure" in tech_details:
                        st.write(f"• **Pricing:** {tech_details['pricing_structure']}")
                    
                    if "last_updated" in tech_details:
                        st.write(f"• **Last Updated:** {tech_details['last_updated']}")
                    st.write("")
                
                # Suitability analysis section
                if "suitability_analysis" in analysis_data and isinstance(analysis_data["suitability_analysis"], dict):
                    st.write("**Suitability Analysis:**")
                    suitability = analysis_data["suitability_analysis"]
                    
                    if "budget" in suitability:
                        st.write(f"• **Budget Fit:** {suitability['budget']}")
                    
                    if "team_expertise" in suitability:
                        st.write(f"• **Team Expertise Fit:** {suitability['team_expertise']}")
                    
                    if "scale" in suitability:
                        st.write(f"• **Scale Fit:** {suitability['scale']}")
            else:
                st.write(str(analysis_data))


if __name__ == "__main__":
    main()


def render_option_selection(kb: KnowledgeBase):
    """Render the option selection interface."""
    st.header("🎯 Step 1: Select Technical Options")
    
    # Category filter
    categories = kb.get_supported_categories()
    selected_category = st.selectbox(
        "Filter by Category (Optional)",
        ["All Categories"] + categories,
        index=0,
        key="category_filter_selectbox"
    )
    
    # Get available options
    if selected_category == "All Categories":
        available_options = kb.get_all_option_names()
    else:
        available_options = kb.get_options_by_category(selected_category)
    
    # Multi-select for options
    selected_options = st.multiselect(
        "Select 2 or more options to compare:",
        available_options,
        default=st.session_state.selected_options,
        key="options_multiselect"
    )
    
    if len(selected_options) >= 2:
        st.session_state.selected_options = selected_options
        
        # Show selected options preview
        st.subheader("📋 Selected Options Preview")
        for option_name in selected_options:
            option_data = kb.get_option_data(option_name)
            if option_data:
                with st.expander(f"📊 {option_name}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Category:** {option_data.category.value.replace('_', ' ').title()}")
                        st.write(f"**Pricing:** {option_data.pricing_model}")
                        st.write(f"**Ease of Use:** {option_data.ease_of_use}/5")
                    with col2:
                        st.write(f"**Scalability:** {option_data.scalability}")
                        st.write(f"**Ecosystem:** {option_data.ecosystem_size.title()}")
                    
                    st.write("**Pros:**")
                    for pro in option_data.pros[:3]:
                        st.write(f"• {pro}")
        
        st.success(f"✅ {len(selected_options)} options selected. Proceed to Step 2!")
    
    elif len(selected_options) == 1:
        st.warning("⚠️ Please select at least 2 options for comparison.")
    else:
        st.info("ℹ️ Select technical options you want to compare.")


def render_constraint_definition():
    """Render the constraint definition interface."""
    st.header("⚙️ Step 2: Define Your Constraints")
    
    if not st.session_state.selected_options:
        st.warning("⚠️ Please select options in Step 1 first.")
        return
    
    st.write(f"Defining constraints for: **{', '.join(st.session_state.selected_options)}**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Project Context")
        
        budget_level = st.selectbox(
            "Budget Level",
            ["Low", "Medium", "High"],
            index=1,
            help="Low: Minimal budget, prefer free/open source. Medium: Moderate budget. High: Budget not a constraint.",
            key="budget_level_selectbox"
        )
        
        expected_scale = st.selectbox(
            "Expected Project Scale",
            ["Small", "Medium", "Large"],
            index=1,
            help="Small: Personal/small team project. Medium: Department/company project. Large: Enterprise/high-traffic.",
            key="expected_scale_selectbox"
        )
        
        team_expertise = st.selectbox(
            "Team Expertise Level",
            ["Beginner", "Intermediate", "Expert"],
            index=1,
            help="Beginner: New to technology. Intermediate: Some experience. Expert: Deep technical knowledge.",
            key="team_expertise_selectbox"
        )
    
    with col2:
        st.subheader("🎯 Priorities (1-5 scale)")
        
        cost_priority = st.slider("Cost Importance", 1, 5, 3, key="cost_priority_slider")
        performance_priority = st.slider("Performance Importance", 1, 5, 3, key="performance_priority_slider")
        ease_of_use_priority = st.slider("Ease of Use Importance", 1, 5, 3, key="ease_of_use_priority_slider")
        scalability_priority = st.slider("Scalability Importance", 1, 5, 3, key="scalability_priority_slider")
    
    # Additional context for AI
    st.subheader("📝 Additional Context (Optional)")
    user_context = st.text_area(
        "Describe your specific project, requirements, or constraints:",
        placeholder="e.g., Building a real-time chat application for 10k users, tight 3-month deadline, team of 3 junior developers...",
        help="This context helps AI provide more tailored recommendations",
        key="user_context_textarea"
    )
    
    if st.button("💾 Save Constraints", key="save_constraints_button"):
        # Create constraints object
        constraints = UserConstraints(
            budget_level=BudgetLevel(budget_level.lower()),
            expected_scale=Scale(expected_scale.lower()),
            team_expertise=ExpertiseLevel(team_expertise.lower()),
            priorities={
                "cost": cost_priority,
                "performance": performance_priority,
                "ease_of_use": ease_of_use_priority,
                "scalability": scalability_priority
            }
        )
        
        st.session_state.user_constraints = constraints
        st.session_state.user_context = user_context if user_context.strip() else None
        st.success("✅ Constraints saved! Proceed to Step 3 for results.")


def render_results(engine: ComparisonEngine):
    """Render the results interface with AI enhancements."""
    st.header("📊 Step 3: Comparison Results")
    
    if not st.session_state.selected_options or not st.session_state.user_constraints:
        st.warning("⚠️ Please complete Steps 1 and 2 first.")
        return
    
    # Generate comparison
    if st.button("🔍 Generate Analysis", key="generate_analysis_button") or st.session_state.comparison_result:
        with st.spinner("Analyzing options..."):
            try:
                if st.session_state.ai_enabled:
                    result = engine.compare_options_with_ai(
                        st.session_state.selected_options,
                        st.session_state.user_constraints,
                        getattr(st.session_state, 'user_context', None)
                    )
                else:
                    result = engine.compare_options(
                        st.session_state.selected_options,
                        st.session_state.user_constraints
                    )
                
                st.session_state.comparison_result = result
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                return
        
        # Display results
        result = st.session_state.comparison_result
        
        # AI Status indicator
        if result.get("ai_enabled", False):
            st.success("🤖 AI-Enhanced Analysis Active")
        else:
            st.info("📊 Standard Analysis (Enable AI in sidebar for enhanced insights)")
        
        # Create tabs for different views
        if result.get("ai_enabled", False):
            tabs = st.tabs([
                "📊 Comparison Table", 
                "🤖 AI Recommendations", 
                "⚖️ Smart Trade-offs", 
                "🔍 AI Insights",
                "📋 Detailed Analysis"
            ])
        else:
            tabs = st.tabs([
                "📊 Comparison Table", 
                "💡 Recommendations", 
                "⚖️ Trade-offs", 
                "📋 Detailed Analysis"
            ])
        
        # Comparison Table Tab
        with tabs[0]:
            render_comparison_table(result["comparison_table"])
        
        # Recommendations Tab
        with tabs[1]:
            if result.get("ai_enabled", False):
                render_ai_recommendations(result.get("enhanced_recommendations", []))
            else:
                render_basic_recommendations(result.get("recommendations"))
        
        # Trade-offs Tab
        with tabs[2]:
            if result.get("ai_enabled", False):
                render_smart_tradeoffs(result.get("smart_tradeoffs", []))
            else:
                render_basic_tradeoffs(result.get("tradeoffs", []))
        
        # AI Insights Tab (only for AI-enabled)
        if result.get("ai_enabled", False):
            with tabs[3]:
                render_ai_insights(result)
        
        # Detailed Analysis Tab
        with tabs[-1]:
            render_detailed_analysis(result["detailed_analysis"])


def render_comparison_table(comparison_table):
    """Render the comparison table."""
    st.subheader("📊 Side-by-Side Comparison")
    
    if comparison_table.rows:
        df = pd.DataFrame(comparison_table.rows)
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("No comparison data available.")


def render_ai_recommendations(enhanced_recommendations):
    """Render AI-enhanced recommendations."""
    st.subheader("🤖 AI-Enhanced Recommendations")
    
    if not enhanced_recommendations:
        st.warning("No AI recommendations available.")
        return
    
    # Primary recommendation
    primary = enhanced_recommendations[0]
    
    st.markdown("### 🎯 Primary Recommendation")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"**Recommended Option:** `{primary.option_name}`")
        st.write(primary.reasoning)
        
        if primary.key_benefits:
            st.markdown("**Key Benefits:**")
            for benefit in primary.key_benefits:
                st.write(f"• {benefit}")
    
    with col2:
        confidence_color = {
            "high": "🟢",
            "medium": "🟡", 
            "low": "🔴"
        }
        st.markdown(f"**Confidence:** {confidence_color.get(primary.confidence, '⚪')} {primary.confidence.title()}")
        
        if primary.success_metrics:
            st.markdown("**Success Metrics:**")
            for metric in primary.success_metrics[:3]:
                st.write(f"• {metric}")
    
    # Implementation strategy
    if primary.implementation_strategy:
        with st.expander("🚀 Implementation Strategy"):
            st.write(primary.implementation_strategy)
    
    # Alternative scenarios
    if primary.alternative_scenarios:
        st.markdown("### 🔄 Alternative Scenarios")
        for scenario in primary.alternative_scenarios[:3]:
            with st.expander(f"Consider {scenario.get('recommended_option', 'Alternative')}"):
                st.write(f"**When:** {scenario.get('condition', 'Specific conditions apply')}")
                st.write(f"**Why:** {scenario.get('reasoning', 'Alternative reasoning')}")
    
    # Alternative recommendations
    if len(enhanced_recommendations) > 1:
        st.markdown("### 🔀 Alternative Options")
        for alt in enhanced_recommendations[1:3]:
            with st.expander(f"Alternative: {alt.option_name}"):
                st.write(alt.reasoning)
                if alt.key_benefits:
                    st.write("**Benefits:**")
                    for benefit in alt.key_benefits[:3]:
                        st.write(f"• {benefit}")


def render_smart_tradeoffs(smart_tradeoffs):
    """Render AI-enhanced trade-off analysis."""
    st.subheader("⚖️ Smart Trade-off Analysis")
    
    if not smart_tradeoffs:
        st.warning("No trade-off analysis available.")
        return
    
    for tradeoff in smart_tradeoffs:
        significance_emoji = "🔥" if tradeoff.significance_score > 0.7 else "⚡" if tradeoff.significance_score > 0.4 else "💡"
        
        with st.expander(f"{significance_emoji} {tradeoff.option_a} vs {tradeoff.option_b} (Significance: {tradeoff.significance_score:.1f})"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Choosing {tradeoff.option_a}:**")
                st.markdown("*Gains:*")
                for gain in tradeoff.choosing_a_gains:
                    st.write(f"✅ {gain}")
                
                st.markdown("*Sacrifices:*")
                for sacrifice in tradeoff.choosing_a_sacrifices:
                    st.write(f"❌ {sacrifice}")
            
            with col2:
                st.markdown(f"**Choosing {tradeoff.option_b}:**")
                st.markdown("*Gains:*")
                for gain in tradeoff.choosing_b_gains:
                    st.write(f"✅ {gain}")
                
                st.markdown("*Sacrifices:*")
                for sacrifice in tradeoff.choosing_b_sacrifices:
                    st.write(f"❌ {sacrifice}")
            
            if tradeoff.contextual_factors:
                st.markdown("**Contextual Factors:**")
                for factor in tradeoff.contextual_factors:
                    st.write(f"🎯 {factor}")
            
            if tradeoff.long_term_implications:
                st.markdown("**Long-term Implications:**")
                st.write(f"🔮 {tradeoff.long_term_implications}")


def render_ai_insights(result):
    """Render AI-generated insights."""
    st.subheader("🔍 AI-Generated Insights")
    
    # Comparison insights
    insights = result.get("comparison_insights", {})
    if insights:
        st.markdown("### 🎯 Key Differentiators")
        for option, differentiator in insights.get("key_differentiators", {}).items():
            st.write(f"**{option}:** {differentiator}")
        
        if insights.get("hidden_considerations"):
            st.markdown("### 🔍 Hidden Considerations")
            for consideration in insights["hidden_considerations"]:
                st.write(f"💡 {consideration}")
        
        if insights.get("future_outlook"):
            st.markdown("### 🔮 Future Outlook")
            for option, outlook in insights["future_outlook"].items():
                st.write(f"**{option}:** {outlook}")
    
    # Contextual advice
    contextual_advice = result.get("contextual_advice")
    if contextual_advice:
        st.markdown("### 🎯 Contextual Advice")
        
        if contextual_advice.get("strategic_insights"):
            st.markdown("**Strategic Insights:**")
            for insight in contextual_advice["strategic_insights"]:
                st.write(f"🎯 {insight}")
        
        if contextual_advice.get("tactical_recommendations"):
            st.markdown("**Tactical Recommendations:**")
            for rec in contextual_advice["tactical_recommendations"]:
                st.write(f"⚡ {rec}")
        
        if contextual_advice.get("risk_mitigation"):
            st.markdown("**Risk Mitigation:**")
            for risk in contextual_advice["risk_mitigation"]:
                st.write(f"🛡️ {risk}")


def render_basic_recommendations(recommendations):
    """Render basic recommendations."""
    st.subheader("💡 Recommendations")
    
    if not recommendations:
        st.warning("No recommendations available.")
        return
    
    # Primary recommendation
    primary = recommendations.primary_recommendation
    st.markdown("### 🎯 Primary Recommendation")
    st.markdown(f"**Recommended Option:** `{primary.option_name}`")
    st.write(primary.explanation)
    
    if primary.alternatives:
        st.markdown("**Consider alternatives if:**")
        for alt_option, condition in primary.alternatives.items():
            st.write(f"• **{alt_option}:** {condition}")
    
    # Alternative recommendations
    if recommendations.alternative_recommendations:
        st.markdown("### 🔀 Alternative Options")
        for alt in recommendations.alternative_recommendations:
            with st.expander(f"Alternative: {alt.option_name}"):
                st.write(alt.explanation)


def render_basic_tradeoffs(tradeoffs):
    """Render basic trade-off analysis."""
    st.subheader("⚖️ Trade-off Analysis")
    
    if not tradeoffs:
        st.warning("No trade-off analysis available.")
        return
    
    for tradeoff in tradeoffs[:3]:  # Show top 3
        with st.expander(f"{tradeoff.option_a} vs {tradeoff.option_b}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Choosing {tradeoff.option_a}:**")
                st.markdown("*Gains:*")
                for gain in tradeoff.gains_choosing_a:
                    st.write(f"✅ {gain}")
                
                st.markdown("*Sacrifices:*")
                for sacrifice in tradeoff.sacrifices_choosing_a:
                    st.write(f"❌ {sacrifice}")


def render_detailed_analysis(detailed_analysis):
    """Render detailed analysis for each option."""
    st.subheader("📋 Detailed Analysis")
    
    if not detailed_analysis.option_analyses:
        st.warning("No detailed analysis available.")
        return
    
    for option_name, analysis in detailed_analysis.option_analyses.items():
        with st.expander(f"📊 {option_name} - Detailed Analysis"):
            st.write(analysis["overview"])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Strengths:**")
                for strength in analysis["strengths"]:
                    st.write(f"✅ {strength}")
                
                st.markdown("**Use Cases:**")
                for use_case in analysis["use_cases"]:
                    st.write(f"🎯 {use_case}")
            
            with col2:
                st.markdown("**Weaknesses:**")
                for weakness in analysis["weaknesses"]:
                    st.write(f"❌ {weakness}")
                
                if "suitability_analysis" in analysis:
                    st.markdown("**Suitability:**")
                    for aspect, suitability in analysis["suitability_analysis"].items():
                        st.write(f"• **{aspect.replace('_', ' ').title()}:** {suitability}")


if __name__ == "__main__":
    main()