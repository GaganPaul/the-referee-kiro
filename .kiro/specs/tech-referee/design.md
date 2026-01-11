# Design Document: The Referee

## Overview

The Referee is a Streamlit web application that provides structured technical option comparisons with trade-off analysis and conditional recommendations. The application follows a multi-step workflow: option input → constraint definition → analysis generation → interactive results display.

The system architecture emphasizes modularity, maintainability, and extensibility to support various technical domains (cloud services, databases, frameworks, APIs, etc.).

## Architecture

### High-Level Architecture

```mermaid
graph TB
    A[Streamlit UI] --> B[Comparison Engine]
    B --> C[Knowledge Base]
    B --> D[Analysis Generator]
    D --> E[Trade-off Analyzer]
    D --> F[Recommendation Engine]
    C --> G[Data Storage JSON]
    
    subgraph "Core Components"
        B
        D
        E
        F
    end
    
    subgraph "Data Layer"
        C
        G
    end
```

### Component Responsibilities

- **Streamlit UI**: User interface, input validation, results display
- **Comparison Engine**: Orchestrates analysis workflow, coordinates components
- **Knowledge Base**: Manages technical option data, provides lookup services
- **Analysis Generator**: Creates comparison tables and detailed analysis
- **Trade-off Analyzer**: Generates gain/sacrifice analysis for option pairs
- **Recommendation Engine**: Produces conditional recommendations based on constraints

## Components and Interfaces

### 1. Streamlit Application (`app.py`)

**Responsibilities:**
- Main application entry point
- UI layout and navigation
- User input collection and validation
- Results display and interaction

**Key Functions:**
```python
def main() -> None
def render_option_input() -> List[Dict]
def render_constraint_input() -> Dict
def render_results(comparison_result: ComparisonResult) -> None
```

### 2. Comparison Engine (`comparison_engine.py`)

**Responsibilities:**
- Orchestrate comparison workflow
- Coordinate between components
- Validate inputs and handle errors

**Interface:**
```python
class ComparisonEngine:
    def compare_options(
        self, 
        options: List[str], 
        constraints: UserConstraints
    ) -> ComparisonResult
    
    def validate_options(self, options: List[str]) -> bool
```

### 3. Knowledge Base (`knowledge_base.py`)

**Responsibilities:**
- Store and retrieve technical option data
- Provide structured information about options
- Handle data updates and validation

**Interface:**
```python
class KnowledgeBase:
    def get_option_data(self, option_name: str) -> OptionData
    def get_supported_categories() -> List[str]
    def validate_option_exists(self, option_name: str) -> bool
```

### 4. Analysis Generator (`analysis_generator.py`)

**Responsibilities:**
- Generate comparison tables
- Create detailed pros/cons analysis
- Format results for display

**Interface:**
```python
class AnalysisGenerator:
    def generate_comparison_table(
        self, 
        options: List[OptionData]
    ) -> ComparisonTable
    
    def generate_detailed_analysis(
        self, 
        options: List[OptionData]
    ) -> DetailedAnalysis
```

### 5. Trade-off Analyzer (`tradeoff_analyzer.py`)

**Responsibilities:**
- Analyze gains and sacrifices between options
- Generate pairwise trade-off comparisons
- Highlight significant trade-offs

**Interface:**
```python
class TradeoffAnalyzer:
    def analyze_tradeoffs(
        self, 
        option_a: OptionData, 
        option_b: OptionData
    ) -> TradeoffAnalysis
    
    def get_significant_tradeoffs(
        self, 
        options: List[OptionData], 
        constraints: UserConstraints
    ) -> List[TradeoffAnalysis]
```

### 6. Recommendation Engine (`recommendation_engine.py`)

**Responsibilities:**
- Generate conditional recommendations
- Explain reasoning behind recommendations
- Provide alternative scenarios

**Interface:**
```python
class RecommendationEngine:
    def generate_recommendations(
        self, 
        options: List[OptionData], 
        constraints: UserConstraints
    ) -> RecommendationResult
    
    def explain_conditions(
        self, 
        recommendation: Recommendation
    ) -> str
```

## Data Models

### Core Data Structures

```python
@dataclass
class OptionData:
    name: str
    category: str
    pricing_model: str
    scalability: str
    ease_of_use: int  # 1-5 scale
    ecosystem_size: str
    pros: List[str]
    cons: List[str]
    typical_use_cases: List[str]
    
@dataclass
class UserConstraints:
    budget_level: str  # "low", "medium", "high"
    expected_scale: str  # "small", "medium", "large"
    team_expertise: str  # "beginner", "intermediate", "expert"
    priorities: Dict[str, int]  # factor -> weight (1-5)
    
@dataclass
class ComparisonResult:
    comparison_table: ComparisonTable
    detailed_analysis: DetailedAnalysis
    tradeoff_analysis: List[TradeoffAnalysis]
    recommendations: RecommendationResult
    
@dataclass
class TradeoffAnalysis:
    option_a: str
    option_b: str
    gains_choosing_a: List[str]
    sacrifices_choosing_a: List[str]
    significance_score: float
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, I identified several properties that can be consolidated to eliminate redundancy:

- Properties 4.1 and 4.2 (gains and sacrifices) can be combined into a single comprehensive trade-off completeness property
- Properties 3.2 and 3.3 (required fields and pros/cons) can be combined into analysis completeness property
- Properties 7.2 and 7.5 (validation and error handling) share similar validation logic and can be consolidated

### Core Properties

**Property 1: Option Data Capture Consistency**
*For any* valid option name and category pair, when a user adds an option, the system should capture and store both the name and category accurately
**Validates: Requirements 1.2**

**Property 2: Minimum Options Validation**
*For any* list of options with fewer than 2 items, the validation should reject the submission and require at least 2 options
**Validates: Requirements 1.3**

**Property 3: Invalid Input Error Handling**
*For any* invalid input (empty strings, null values, unsupported categories), the system should display clear error messages and prevent submission
**Validates: Requirements 1.4**

**Property 4: Priority Ranking Consistency**
*For any* valid set of priority factors and weights, the system should accept and store the ranking without data loss or corruption
**Validates: Requirements 2.4**

**Property 5: Constraint Validation Completeness**
*For any* combination of constraint fields where required fields are missing, the system should prevent proceeding and indicate which fields need completion
**Validates: Requirements 2.5**

**Property 6: Comparison Table Generation**
*For any* valid set of 2 or more options, the comparison engine should generate a table containing all requested options with complete data
**Validates: Requirements 3.1**

**Property 7: Analysis Completeness**
*For any* generated comparison, the output should include pricing models, scalability information, ease of use ratings, ecosystem integration details, and detailed pros/cons for each option
**Validates: Requirements 3.2, 3.3**

**Property 8: Trade-off Analysis Completeness**
*For any* pair of options, the trade-off analysis should explicitly state both what is gained and what is sacrificed when choosing one option over the other
**Validates: Requirements 4.1, 4.2**

**Property 9: Pairwise Analysis Coverage**
*For any* set of N options where N ≥ 2, the system should generate exactly N×(N-1)/2 unique pairwise trade-off analyses covering all possible option combinations
**Validates: Requirements 4.3**

**Property 10: Trade-off Significance Ranking**
*For any* set of options and user constraints, the system should calculate and rank trade-offs by significance score, highlighting the most relevant trade-offs for the given constraints
**Validates: Requirements 4.5**

**Property 11: Conditional Recommendation Generation**
*For any* valid set of options and constraints, the system should generate recommendations that change appropriately when constraints are modified
**Validates: Requirements 5.1**

**Property 12: Recommendation Explanation Completeness**
*For any* generated recommendation, the system should provide an explanation of why the option fits the given constraints
**Validates: Requirements 5.2**

**Property 13: Alternative Scenario Provision**
*For any* recommendation, the system should specify conditions under which alternative options would become better choices
**Validates: Requirements 5.3**

**Property 14: Non-Absolute Recommendation Language**
*For any* recommendation output, the system should avoid declaring any single option as universally "best" without conditional qualifiers
**Validates: Requirements 5.4**

**Property 15: Constraint Change Impact Explanation**
*For any* change in user constraints, the system should explain how the recommendations would change as a result
**Validates: Requirements 5.5**

**Property 16: Data Structure Validation**
*For any* stored comparison data, the data should conform to the defined schema with all required fields present and properly typed
**Validates: Requirements 7.1**

**Property 17: Data Validation and Error Handling**
*For any* new option data that is incomplete or invalid, the system should validate completeness, reject invalid data, and handle missing data scenarios gracefully
**Validates: Requirements 7.2, 7.5**

**Property 18: Data Update Consistency**
*For any* update to pricing, features, or other dynamic information, the changes should be properly applied and reflected in subsequent comparisons
**Validates: Requirements 7.3**

**Property 19: Data Freshness Indication**
*For any* displayed information, the system should include indicators showing when the data was last updated
**Validates: Requirements 7.4**

**Property 20: Error Recovery and Messaging**
*For any* error condition that occurs during system operation, the system should provide helpful error messages and recovery suggestions
**Validates: Requirements 8.3**

**Property 21: Performance Bounds**
*For any* comparison request with reasonable input size (≤10 options), the system should complete analysis and display results within 30 seconds
**Validates: Requirements 8.4**

## Error Handling

### Input Validation Errors
- **Invalid Options**: Display specific error messages for unsupported option names or categories
- **Insufficient Options**: Require minimum 2 options with clear messaging
- **Missing Constraints**: Prevent progression when required constraint fields are empty
- **Invalid Priority Rankings**: Validate priority weights are within acceptable ranges

### System Errors
- **Data Loading Failures**: Graceful degradation when knowledge base is unavailable
- **Analysis Generation Errors**: Fallback to basic comparison when advanced analysis fails
- **Performance Issues**: Timeout handling with partial results display
- **Export Failures**: Clear error messages with alternative export options

### Recovery Strategies
- **Auto-save**: Preserve user input during session to prevent data loss
- **Retry Mechanisms**: Automatic retry for transient failures
- **Fallback Options**: Simplified analysis when full analysis fails
- **User Guidance**: Clear instructions for resolving common error conditions

## Testing Strategy

### Dual Testing Approach

The application will use both unit tests and property-based tests to ensure comprehensive coverage:

**Unit Tests:**
- Verify specific examples and edge cases
- Test UI component rendering and interaction
- Validate specific data scenarios and error conditions
- Test integration points between components

**Property-Based Tests:**
- Verify universal properties across all valid inputs
- Test system behavior with randomly generated option combinations
- Validate constraint handling across all possible constraint combinations
- Ensure recommendation consistency across different scenarios

### Property-Based Testing Configuration

- **Framework**: Hypothesis (Python property-based testing library)
- **Test Iterations**: Minimum 100 iterations per property test
- **Test Tagging**: Each property test tagged with format: **Feature: tech-referee, Property {number}: {property_text}**
- **Coverage**: Each correctness property implemented as a single property-based test

### Testing Implementation Guidelines

**Property Test Focus Areas:**
- Input validation across all possible input combinations
- Analysis generation consistency for various option sets
- Trade-off analysis completeness for all option pairs
- Recommendation logic across different constraint scenarios
- Data validation and error handling for various data states

**Unit Test Focus Areas:**
- Streamlit UI component functionality
- Specific error message content and formatting
- Export functionality and file generation
- Visual element presence and layout
- Integration between UI and backend components

**Test Data Management:**
- Structured test data sets for consistent testing
- Mock data generators for property-based tests
- Real-world option data samples for integration testing
- Edge case data sets for boundary testing

Now I'll analyze the acceptance criteria to determine which ones can be tested as properties:

<function_calls>
<invoke name="prework">
<parameter name="featureName">tech-referee