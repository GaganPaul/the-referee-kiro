"""
Knowledge base for storing and managing technical option data.
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from models import OptionData, Category


class KnowledgeBase:
    """Manages technical option data with JSON storage."""
    
    def __init__(self, data_file: str = "tech_options.json"):
        """Initialize knowledge base with data file."""
        self.data_file = data_file
        self._options: Dict[str, OptionData] = {}
        self._load_data()
    
    def _load_data(self) -> None:
        """Load data from JSON file or create default data."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self._options = self._deserialize_options(data)
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Error loading data file: {e}. Creating default data.")
                self._create_default_data()
        else:
            self._create_default_data()
    
    def _create_default_data(self) -> None:
        """Create default technical options data."""
        default_options = [
            # Cloud Storage Options
            OptionData(
                name="AWS S3",
                category=Category.CLOUD_STORAGE,
                pricing_model="Pay-per-use with multiple storage classes (Standard, IA, Glacier)",
                scalability="Virtually unlimited",
                ease_of_use=3,
                ecosystem_size="large",
                pros=[
                    "Most mature service with extensive documentation",
                    "Largest ecosystem of third-party integrations", 
                    "Multiple storage classes for cost optimization",
                    "Strong CDN integration with CloudFront",
                    "Comprehensive security features"
                ],
                cons=[
                    "Steeper learning curve for beginners",
                    "Can become expensive without proper optimization",
                    "Complex pricing structure with many variables",
                    "Overwhelming number of configuration options"
                ],
                typical_use_cases=[
                    "Web applications with high traffic",
                    "Data backup and archival",
                    "Content distribution",
                    "Data lakes and analytics"
                ]
            ),
            OptionData(
                name="Google Cloud Storage",
                category=Category.CLOUD_STORAGE,
                pricing_model="Pay-per-use with lifecycle management",
                scalability="Virtually unlimited",
                ease_of_use=4,
                ecosystem_size="medium",
                pros=[
                    "Cleanest, most intuitive interface",
                    "Excellent developer experience and documentation",
                    "Strong integration with Google's AI/ML services",
                    "Competitive pricing, especially for frequent access",
                    "Always-free tier (5GB permanent)"
                ],
                cons=[
                    "Smaller ecosystem compared to AWS",
                    "Less third-party tooling available",
                    "Fewer storage class options",
                    "Limited enterprise features compared to competitors"
                ],
                typical_use_cases=[
                    "Startups and small businesses",
                    "AI/ML applications",
                    "Simple web applications",
                    "Development and testing"
                ]
            ),
            OptionData(
                name="Azure Blob Storage",
                category=Category.CLOUD_STORAGE,
                pricing_model="Pay-per-use with hot/cool/archive tiers",
                scalability="Virtually unlimited",
                ease_of_use=3,
                ecosystem_size="medium",
                pros=[
                    "Excellent integration with Microsoft ecosystem",
                    "Strong enterprise security and compliance features",
                    "Good pricing for infrequent access scenarios",
                    "Seamless integration with Office 365",
                    "Good performance for Windows-based applications"
                ],
                cons=[
                    "More complex for non-Microsoft stacks",
                    "Interface can be overwhelming for beginners",
                    "Smaller community and fewer tutorials",
                    "Less competitive pricing for frequent access"
                ],
                typical_use_cases=[
                    "Enterprise applications",
                    "Microsoft-stack applications",
                    "Compliance-heavy industries",
                    "Hybrid cloud scenarios"
                ]
            ),
            # Database Options
            OptionData(
                name="PostgreSQL",
                category=Category.DATABASE,
                pricing_model="Open source, hosting costs vary by provider",
                scalability="Excellent with proper configuration",
                ease_of_use=3,
                ecosystem_size="large",
                pros=[
                    "Powerful SQL features and extensibility",
                    "Strong ACID compliance and data integrity",
                    "Excellent performance for complex queries",
                    "Large community and extensive documentation",
                    "No licensing costs"
                ],
                cons=[
                    "Requires more configuration and tuning",
                    "Steeper learning curve for beginners",
                    "Can be resource-intensive",
                    "Backup and recovery requires planning"
                ],
                typical_use_cases=[
                    "Complex web applications",
                    "Data analytics and reporting",
                    "Financial applications",
                    "Applications requiring complex queries"
                ]
            ),
            OptionData(
                name="MongoDB",
                category=Category.DATABASE,
                pricing_model="Open source with commercial licensing options",
                scalability="Excellent horizontal scaling",
                ease_of_use=4,
                ecosystem_size="large",
                pros=[
                    "Flexible document-based data model",
                    "Easy to scale horizontally",
                    "Great for rapid development and prototyping",
                    "Strong community and ecosystem",
                    "Good performance for read-heavy workloads"
                ],
                cons=[
                    "Less mature for complex transactions",
                    "Can consume more storage space",
                    "Learning curve for SQL developers",
                    "Potential for inconsistent data without careful design"
                ],
                typical_use_cases=[
                    "Content management systems",
                    "Real-time applications",
                    "IoT data collection",
                    "Rapid prototyping"
                ]
            ),
            # Framework Options
            OptionData(
                name="React",
                category=Category.FRAMEWORK,
                pricing_model="Free and open source",
                scalability="Excellent for large applications",
                ease_of_use=3,
                ecosystem_size="large",
                pros=[
                    "Large ecosystem and community support",
                    "Component-based architecture",
                    "Strong performance with virtual DOM",
                    "Backed by Meta (Facebook)",
                    "Excellent developer tools"
                ],
                cons=[
                    "Steep learning curve for beginners",
                    "Rapid ecosystem changes",
                    "Requires additional libraries for full functionality",
                    "JSX syntax can be confusing initially"
                ],
                typical_use_cases=[
                    "Single-page applications",
                    "Complex user interfaces",
                    "Large-scale web applications",
                    "Mobile apps with React Native"
                ]
            ),
            OptionData(
                name="Vue.js",
                category=Category.FRAMEWORK,
                pricing_model="Free and open source",
                scalability="Good for medium to large applications",
                ease_of_use=4,
                ecosystem_size="medium",
                pros=[
                    "Gentle learning curve",
                    "Excellent documentation",
                    "Progressive adoption possible",
                    "Good performance",
                    "Clean and intuitive syntax"
                ],
                cons=[
                    "Smaller ecosystem compared to React",
                    "Less job market demand",
                    "Fewer large-scale enterprise adoptions",
                    "Some advanced features require additional setup"
                ],
                typical_use_cases=[
                    "Small to medium web applications",
                    "Prototyping and MVPs",
                    "Teams new to modern frameworks",
                    "Progressive enhancement of existing apps"
                ]
            )
        ]
        
        for option in default_options:
            self._options[option.name] = option
        
        self._save_data()
    
    def _serialize_options(self) -> Dict:
        """Serialize options to JSON-compatible format."""
        serialized = {}
        for name, option in self._options.items():
            serialized[name] = {
                "name": option.name,
                "category": option.category.value,
                "pricing_model": option.pricing_model,
                "scalability": option.scalability,
                "ease_of_use": option.ease_of_use,
                "ecosystem_size": option.ecosystem_size,
                "pros": option.pros,
                "cons": option.cons,
                "typical_use_cases": option.typical_use_cases,
                "last_updated": option.last_updated.isoformat()
            }
        return serialized
    
    def _deserialize_options(self, data: Dict) -> Dict[str, OptionData]:
        """Deserialize options from JSON format."""
        options = {}
        for name, option_data in data.items():
            options[name] = OptionData(
                name=option_data["name"],
                category=Category(option_data["category"]),
                pricing_model=option_data["pricing_model"],
                scalability=option_data["scalability"],
                ease_of_use=option_data["ease_of_use"],
                ecosystem_size=option_data["ecosystem_size"],
                pros=option_data["pros"],
                cons=option_data["cons"],
                typical_use_cases=option_data["typical_use_cases"],
                last_updated=datetime.fromisoformat(option_data["last_updated"])
            )
        return options
    
    def _save_data(self) -> None:
        """Save current data to JSON file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self._serialize_options(), f, indent=2)
        except IOError as e:
            print(f"Error saving data file: {e}")
    
    def get_option_data(self, option_name: str) -> Optional[OptionData]:
        """Get option data by name."""
        return self._options.get(option_name)
    
    def get_supported_categories(self) -> List[str]:
        """Get list of supported categories."""
        return [category.value for category in Category]
    
    def validate_option_exists(self, option_name: str) -> bool:
        """Check if an option exists in the knowledge base."""
        return option_name in self._options
    
    def get_options_by_category(self, category: Category) -> List[OptionData]:
        """Get all options in a specific category."""
        return [option for option in self._options.values() if option.category == category]
    
    def get_all_options(self) -> List[OptionData]:
        """Get all available options."""
        return list(self._options.values())
    
    def get_all_option_names(self) -> List[str]:
        """Get all available option names."""
        return list(self._options.keys())
    
    def add_option(self, option: OptionData) -> bool:
        """Add a new option to the knowledge base."""
        try:
            # Validate the option
            if not option.name.strip():
                raise ValueError("Option name cannot be empty")
            
            self._options[option.name] = option
            self._save_data()
            return True
        except Exception as e:
            print(f"Error adding option: {e}")
            return False
    
    def update_option(self, option_name: str, updated_option: OptionData) -> bool:
        """Update an existing option."""
        try:
            if option_name not in self._options:
                raise ValueError(f"Option '{option_name}' not found")
            
            self._options[option_name] = updated_option
            self._save_data()
            return True
        except Exception as e:
            print(f"Error updating option: {e}")
            return False
    
    def remove_option(self, option_name: str) -> bool:
        """Remove an option from the knowledge base."""
        try:
            if option_name not in self._options:
                raise ValueError(f"Option '{option_name}' not found")
            
            del self._options[option_name]
            self._save_data()
            return True
        except Exception as e:
            print(f"Error removing option: {e}")
            return False
    
    def get_data_freshness(self, option_name: str) -> Optional[datetime]:
        """Get the last updated timestamp for an option."""
        option = self.get_option_data(option_name)
        return option.last_updated if option else None
    
    def update_pricing_info(self, option_name: str, new_pricing_model: str) -> bool:
        """Update pricing information for an option."""
        try:
            option = self.get_option_data(option_name)
            if not option:
                raise ValueError(f"Option '{option_name}' not found")
            
            # Create updated option with new pricing and current timestamp
            updated_option = OptionData(
                name=option.name,
                category=option.category,
                pricing_model=new_pricing_model,
                scalability=option.scalability,
                ease_of_use=option.ease_of_use,
                ecosystem_size=option.ecosystem_size,
                pros=option.pros,
                cons=option.cons,
                typical_use_cases=option.typical_use_cases,
                last_updated=datetime.now()
            )
            
            return self.update_option(option_name, updated_option)
        except Exception as e:
            print(f"Error updating pricing info: {e}")
            return False
    
    def update_features(self, option_name: str, new_pros: List[str] = None, 
                       new_cons: List[str] = None) -> bool:
        """Update feature information (pros/cons) for an option."""
        try:
            option = self.get_option_data(option_name)
            if not option:
                raise ValueError(f"Option '{option_name}' not found")
            
            # Use existing values if not provided
            pros = new_pros if new_pros is not None else option.pros
            cons = new_cons if new_cons is not None else option.cons
            
            # Create updated option with new features and current timestamp
            updated_option = OptionData(
                name=option.name,
                category=option.category,
                pricing_model=option.pricing_model,
                scalability=option.scalability,
                ease_of_use=option.ease_of_use,
                ecosystem_size=option.ecosystem_size,
                pros=pros,
                cons=cons,
                typical_use_cases=option.typical_use_cases,
                last_updated=datetime.now()
            )
            
            return self.update_option(option_name, updated_option)
        except Exception as e:
            print(f"Error updating features: {e}")
            return False
    
    def get_stale_options(self, days_threshold: int = 30) -> List[str]:
        """Get list of options that haven't been updated in specified days."""
        from datetime import timedelta
        
        threshold_date = datetime.now() - timedelta(days=days_threshold)
        stale_options = []
        
        for name, option in self._options.items():
            if option.last_updated < threshold_date:
                stale_options.append(name)
        
        return stale_options
    
    def get_freshness_indicator(self, option_name: str) -> str:
        """Get a human-readable freshness indicator for an option."""
        freshness = self.get_data_freshness(option_name)
        if not freshness:
            return "Unknown"
        
        from datetime import timedelta
        now = datetime.now()
        age = now - freshness
        
        if age < timedelta(days=7):
            return "Fresh (< 1 week)"
        elif age < timedelta(days=30):
            return "Recent (< 1 month)"
        elif age < timedelta(days=90):
            return "Moderate (< 3 months)"
        else:
            return "Stale (> 3 months)"