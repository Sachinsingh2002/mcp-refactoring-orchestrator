# 🏗️ Architecture Documentation

## System Overview

The AI-Powered Codebase Refactoring Orchestrator is a multi-agent system that automates code refactoring using Archestra's MCP platform.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Refactoring Orchestrator                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Workflow Coordinator                          │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Code       │  │   Pattern    │  │ Refactoring  │    │
│  │   Analyzer   │  │   Detector   │  │   Planner    │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│         │                  │                  │            │
│         └──────────────────┼──────────────────┘            │
│                            │                                │
│                  ┌─────────▼─────────┐                      │
│                  │ Code Transformer  │                      │
│                  └─────────┬─────────┘                      │
│                            │                                │
│         ┌──────────────────┼──────────────────┐              │
│         │                  │                  │              │
│  ┌──────▼──────┐  ┌───────▼───────┐  ┌──────▼──────┐      │
│  │   Test      │  │    Safety     │  │   Git       │      │
│  │ Generator   │  │   Validator   │  │ Operations  │      │
│  └─────────────┘  └───────────────┘  └─────────────┘      │
└────────────────────────────┼────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
   ┌────▼────┐         ┌────▼────┐         ┌────▼────┐
   │ GitHub  │         │  File   │         │   Git   │
   │   MCP   │         │System MCP│        │   MCP   │
   └─────────┘         └─────────┘         └─────────┘
```

## Component Details

### 1. Orchestrator Layer

**RefactoringOrchestrator**
- Coordinates all agents
- Manages workflow execution
- Handles context passing between agents
- Manages approval workflows

### 2. Agent Layer

#### Code Analyzer Agent
- **Purpose**: Identifies code smells and technical debt
- **Input**: Codebase files
- **Output**: List of issues with severity
- **LLM Model**: GPT-3.5-turbo (fast analysis)

#### Pattern Detector Agent
- **Purpose**: Finds duplicate code and inconsistent patterns
- **Input**: Codebase files
- **Output**: Duplicates and inconsistencies
- **LLM Model**: GPT-3.5-turbo

#### Refactoring Planner Agent
- **Purpose**: Creates safe refactoring plans
- **Input**: Analysis results
- **Output**: Prioritized refactoring plan
- **LLM Model**: GPT-4 (complex planning)

#### Code Transformer Agent
- **Purpose**: Executes refactoring changes
- **Input**: Refactoring plan
- **Output**: Transformed code files
- **LLM Model**: GPT-4 (code generation)
- **Security**: Requires approval for changes

#### Test Generator Agent
- **Purpose**: Generates tests for refactored code
- **Input**: Transformed files
- **Output**: Test files
- **LLM Model**: GPT-3.5-turbo

#### Safety Validator Agent
- **Purpose**: Validates changes and manages rollback
- **Input**: Transformed files and tests
- **Output**: Validation results
- **LLM Model**: GPT-3.5-turbo

### 3. MCP Server Layer

#### GitHub MCP
- Repository access
- File reading
- Branch creation
- Pull request management

#### File System MCP
- File read/write operations
- Backup/restore functionality
- File listing and statistics

#### Git MCP
- Branch management
- Commit operations
- Rollback functionality
- Status checking

## Workflow

### Phase 1: Analysis (Parallel)
1. Code Analyzer scans codebase
2. Pattern Detector finds duplicates
3. Results combined for planning

### Phase 2: Planning
1. Refactoring Planner creates plan
2. Tasks prioritized
3. Effort and risk estimated

### Phase 3: Approval (Optional)
1. Plan reviewed
2. User approval required
3. Proceed or cancel

### Phase 4: Transformation
1. Code Transformer executes changes
2. Files backed up
3. Changes committed to branch

### Phase 5: Test Generation
1. Test Generator creates tests
2. Tests written to files
3. Test coverage ensured

### Phase 6: Validation
1. Safety Validator checks syntax
2. Tests executed
3. File integrity verified
4. Rollback if validation fails

## Security Features

1. **Approval Workflows**: Destructive changes require approval
2. **Backup System**: All changes backed up before transformation
3. **Rollback Capability**: Automatic rollback on validation failure
4. **Branch Isolation**: Changes made in separate branches
5. **Validation Checks**: Multiple validation layers

## Data Flow

```
Codebase → Analysis → Planning → Approval → Transformation → Testing → Validation → Merge
```

## Error Handling

- **Syntax Errors**: Detected and reported
- **Test Failures**: Trigger rollback
- **File Errors**: Logged and handled gracefully
- **LLM Errors**: Fallback to simpler parsing

## Performance Considerations

- **Parallel Execution**: Analysis agents run in parallel
- **File Limiting**: Large codebases processed in batches
- **Token Management**: Code content limited for LLM calls
- **Caching**: Results cached between phases

## Extensibility

The system is designed to be extensible:
- New agents can be added easily
- MCP servers can be added for new integrations
- Workflow can be customized via configuration
- LLM models can be swapped

## Integration with Archestra

- Uses Archestra's MCP protocol
- Agents can be deployed to Archestra platform
- Observability through Archestra dashboard
- Security guardrails via Archestra features
- Cost control through Archestra's LLM routing

