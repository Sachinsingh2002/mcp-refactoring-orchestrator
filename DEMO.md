# 🎬 Demo Guide

## Quick Demo Script

### 1. Setup Demo Codebase

Create a sample codebase with issues to refactor:

```bash
# Create demo workspace
mkdir -p workspace/demo_project

# Create sample Python files with issues
cat > workspace/demo_project/main.py << 'EOF'
# Sample code with issues
def calculate_total(items):
    total = 0
    for item in items:
        total = total + item.price
    return total

def calculate_total_again(items):
    total = 0
    for item in items:
        total = total + item.price
    return total

def process_data(data):
    result = []
    for i in range(len(data)):
        if data[i] > 0:
            result.append(data[i] * 2)
    return result

class User:
    def __init__(self, name, email, age):
        self.name = name
        self.email = email
        self.age = age
    
    def get_info(self):
        return self.name + " " + self.email + " " + str(self.age)
EOF
```

### 2. Run Refactoring

```bash
# Run the orchestrator
python main.py --codebase-path demo_project --no-approval

# Or with approval (interactive)
python main.py --codebase-path demo_project
```

### 3. Expected Output

The system will:
1. ✅ Analyze code and find issues (duplicates, code smells)
2. ✅ Detect patterns (duplicate functions, inconsistent styles)
3. ✅ Create refactoring plan
4. ✅ Transform code (remove duplicates, improve quality)
5. ✅ Generate tests
6. ✅ Validate changes

## Demo Scenarios

### Scenario 1: Duplicate Code Removal
- **Before**: Two identical `calculate_total` functions
- **After**: Single function extracted to utility

### Scenario 2: Code Quality Improvement
- **Before**: Long methods, magic numbers
- **After**: Refactored with better structure

### Scenario 3: Pattern Standardization
- **Before**: Inconsistent coding styles
- **After**: Standardized patterns

## Presentation Tips

1. **Show Before/After**: Display code before and after refactoring
2. **Highlight Issues**: Show detected issues and their severity
3. **Show Plan**: Display the refactoring plan created by AI
4. **Demonstrate Safety**: Show validation and rollback capabilities
5. **Show Multi-Agent**: Explain how 6 agents work together

## Key Talking Points

- **Multi-Agent System**: 6 specialized agents orchestrated together
- **Safety First**: Validation and rollback prevent breaking changes
- **AI-Powered**: LLM analyzes and transforms code intelligently
- **Production Ready**: Actually useful for real projects
- **100% Free**: No paid subscriptions required

