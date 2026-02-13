"""
Code Transformer Agent - Executes refactoring changes
"""
from typing import Dict, Any, List
from utils.base_agent import BaseAgent
from mcp_servers.filesystem_mcp import FileSystemMCP
from mcp_servers.git_mcp import GitMCP


class CodeTransformerAgent(BaseAgent):
    """Executes refactoring changes safely"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Code Transformer Agent",
            description="Executes refactoring changes",
            config=config
        )
        self.fs_mcp = FileSystemMCP()
        self.git_mcp = GitMCP()
        self.require_approval = True  # Security guardrail
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute refactoring transformations"""
        self.log("Starting code transformation...")
        
        # Get refactoring plan
        refactoring_plan = context.get("refactoring_plan", {})
        plan_tasks = refactoring_plan.get("plan", [])
        
        if not plan_tasks:
            return {
                "status": "error",
                "message": "No refactoring plan provided",
                "changes": []
            }
        
        # Check if approval is required
        if self.require_approval and not context.get("approved", False):
            return {
                "status": "pending_approval",
                "message": "Refactoring requires approval",
                "tasks": plan_tasks,
                "requires_approval": True
            }
        
        # Create backup branch
        branch_name = f"refactor-{context.get('run_id', 'default')}"
        self.git_mcp.create_branch(branch_name)
        self.log(f"Created branch: {branch_name}")
        
        # Execute refactoring tasks
        changes = []
        for task in plan_tasks[:10]:  # Limit to 10 tasks for demo
            self.log(f"Executing task: {task.get('description', 'Unknown')}")
            change = await self._execute_task(task)
            if change:
                changes.append(change)
        
        # Commit changes
        if changes:
            commit_message = f"Refactoring: {len(changes)} files transformed"
            self.git_mcp.commit_changes(commit_message)
            self.log(f"Committed {len(changes)} changes")
        
        return {
            "status": "success",
            "changes": changes,
            "branch": branch_name,
            "files_changed": len(changes)
        }
    
    async def _execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single refactoring task"""
        files = task.get("files", [])
        strategy = task.get("strategy", "")
        description = task.get("description", "")
        
        if not files:
            return None
        
        # Transform each file
        transformed_files = []
        for file_path in files:
            if self.fs_mcp.file_exists(file_path):
                # Create backup
                self.fs_mcp.create_backup(file_path)
                
                # Read original content
                original_content = self.fs_mcp.read_file(file_path)
                if original_content:
                    # Transform code
                    transformed_content = await self._transform_code(
                        original_content, 
                        strategy, 
                        description
                    )
                    
                    # Write transformed content
                    if transformed_content and transformed_content != original_content:
                        self.fs_mcp.write_file(file_path, transformed_content)
                        transformed_files.append(file_path)
                        self.log(f"Transformed {file_path}")
        
        if transformed_files:
            return {
                "task": description,
                "files": transformed_files,
                "status": "success"
            }
        
        return None
    
    async def _transform_code(self, code: str, strategy: str, description: str) -> str:
        """Transform code using LLM"""
        
        system_prompt = """You are a code refactoring expert. Transform code according to the refactoring strategy while:
1. Maintaining functionality exactly
2. Improving code quality
3. Following best practices
4. Preserving all logic and behavior

Return ONLY the refactored code, no explanations."""
        
        prompt = f"""Refactor this code according to the strategy:

STRATEGY: {strategy}
DESCRIPTION: {description}

CODE TO REFACTOR:
```python
{code[:4000]}  # Limit for token efficiency
```

Return the refactored code:"""
        
        response = await self.call_llm(prompt, system_prompt)
        
        # Extract code from response
        transformed_code = self._extract_code(response)
        
        return transformed_code if transformed_code else code
    
    def _extract_code(self, response: str) -> str:
        """Extract code from LLM response"""
        import re
        
        # Try to extract code block
        code_match = re.search(r'```python\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)
        
        code_match = re.search(r'```\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)
        
        # If no code block, assume entire response is code
        return response.strip()

