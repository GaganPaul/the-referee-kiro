#!/usr/bin/env python3
"""
Submission readiness checker for The Referee tool.
Verifies all components are working correctly.
"""

import os
import sys
import subprocess
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists."""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False


def run_tests():
    """Run all tests and check if they pass."""
    print("\n🧪 Running tests...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            # Count passed tests
            lines = result.stdout.split('\n')
            passed_line = [line for line in lines if 'passed' in line and '=' in line]
            if passed_line:
                print(f"✅ All tests passed: {passed_line[-1].strip()}")
            else:
                print("✅ Tests completed successfully")
            return True
        else:
            print(f"❌ Tests failed with return code {result.returncode}")
            print("Error output:", result.stderr[:500])
            return False
    except subprocess.TimeoutExpired:
        print("❌ Tests timed out after 60 seconds")
        return False
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False


def check_app_imports():
    """Check if the app can be imported without errors."""
    print("\n📦 Checking application imports...")
    try:
        sys.path.append('.')
        from app import main
        from knowledge_base import KnowledgeBase
        from comparison_engine import ComparisonEngine
        from models import UserConstraints, BudgetLevel, Scale, ExpertiseLevel
        
        # Test basic functionality
        kb = KnowledgeBase()
        engine = ComparisonEngine(kb)
        
        options = kb.get_all_option_names()[:2]  # Get first 2 options
        if len(options) >= 2:
            constraints = UserConstraints(
                budget_level=BudgetLevel.LOW,
                expected_scale=Scale.MEDIUM,
                team_expertise=ExpertiseLevel.INTERMEDIATE,
                priorities={'cost': 3, 'performance': 3, 'ease_of_use': 3, 'scalability': 3}
            )
            
            result = engine.compare_options(options, constraints)
            print(f"✅ Application imports and basic functionality work")
            print(f"   • Knowledge base has {len(kb.get_all_options())} options")
            print(f"   • Comparison engine generated results for {len(options)} options")
            return True
        else:
            print("❌ Not enough options in knowledge base for testing")
            return False
            
    except Exception as e:
        print(f"❌ Import or functionality error: {e}")
        return False


def check_project_structure():
    """Check if all required files are present."""
    print("📁 Checking project structure...")
    
    required_files = [
        ("app.py", "Main Streamlit application"),
        ("models.py", "Data models"),
        ("knowledge_base.py", "Knowledge base"),
        ("comparison_engine.py", "Comparison engine"),
        ("analysis_generator.py", "Analysis generator"),
        ("tradeoff_analyzer.py", "Trade-off analyzer"),
        ("recommendation_engine.py", "Recommendation engine"),
        ("requirements.txt", "Dependencies"),
        ("README.md", "Documentation"),
        ("demo.py", "Demo script"),
    ]
    
    test_files = [
        ("test_models.py", "Model tests"),
        ("test_knowledge_base.py", "Knowledge base tests"),
        ("test_comparison_engine.py", "Comparison engine tests"),
        ("conftest.py", "Test configuration"),
    ]
    
    all_good = True
    
    print("\n📋 Core application files:")
    for filepath, description in required_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    print("\n🧪 Test files:")
    for filepath, description in test_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    print("\n📂 Kiro configuration:")
    kiro_files = [
        (".kiro/specs/tech-referee/requirements.md", "Requirements spec"),
        (".kiro/specs/tech-referee/design.md", "Design spec"),
        (".kiro/specs/tech-referee/tasks.md", "Tasks spec"),
    ]
    
    for filepath, description in kiro_files:
        check_file_exists(filepath, description)  # Don't fail on these
    
    return all_good


def check_dependencies():
    """Check if all dependencies are installed."""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        "streamlit",
        "pandas", 
        "plotly",
        "hypothesis",
        "pytest",
        "pydantic",
    ]
    
    all_good = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is NOT installed")
            all_good = False
    
    return all_good


def main():
    """Run all checks."""
    print("🎯 THE REFEREE - Submission Readiness Check")
    print("=" * 50)
    
    checks = [
        ("Project Structure", check_project_structure),
        ("Dependencies", check_dependencies),
        ("Application Imports", check_app_imports),
        ("Tests", run_tests),
    ]
    
    all_passed = True
    results = []
    
    for check_name, check_func in checks:
        print(f"\n🔍 {check_name}:")
        try:
            result = check_func()
            results.append((check_name, result))
            if not result:
                all_passed = False
        except Exception as e:
            print(f"❌ {check_name} check failed with error: {e}")
            results.append((check_name, False))
            all_passed = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 SUBMISSION READINESS SUMMARY")
    print("=" * 50)
    
    for check_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {check_name}")
    
    if all_passed:
        print("\n🎉 ALL CHECKS PASSED!")
        print("✅ The Referee tool is ready for submission!")
        print("\n📋 Next steps:")
        print("   1. Start the app: streamlit run app.py")
        print("   2. Test the full workflow in the browser")
        print("   3. Create your blog post documenting the development")
        print("   4. Submit to the AI for Bharat dashboard")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())