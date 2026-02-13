"""
Test Generator Agent - Generates tests for refactored code
"""
from typing import Dict, Any, List
from utils.base_agent import BaseAgent
from mcp_servers.filesystem_mcp import FileSystemMCP


class TestGeneratorAgent(BaseAgent):
    """Generates tests for refactored code"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Test Generator Agent",
            description="Generates tests for refactored code",
            config=config
        )
        self.fs_mcp = FileSystemMCP()
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test generation"""
        self.log("Starting test generation...")
        
        # Get transformed files
        transformation_results = context.get("transformation_results", {})
        changed_files = transformation_results.get("changes", [])
        
        if not changed_files:
            return {
                "status": "error",
                "message": "No transformed files to test",
                "tests": []
            }
        
        # Generate tests for each changed file
        generated_tests = []
        for change in changed_files:
            files = change.get("files", [])
            for file_path in files:
                self.log(f"Generating tests for {file_path}...")
                tests = await self._generate_tests_for_file(file_path)
                if tests:
                    generated_tests.extend(tests)
        
        # Write test files
        test_files = []
        for test in generated_tests:
            test_file_path = test.get("file_path")
            test_content = test.get("content")
            if test_file_path and test_content:
                if self.fs_mcp.write_file(test_file_path, test_content):
                    test_files.append(test_file_path)
                    self.log(f"Created test file: {test_file_path}")
        
        self.log(f"Generated {len(test_files)} test files")
        
        return {
            "status": "success",
            "tests": generated_tests,
            "test_files": test_files,
            "total_tests": len(generated_tests)
        }
    
    async def _generate_tests_for_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Generate tests for a specific file"""
        # Read the file
        content = self.fs_mcp.read_file(file_path)
        if not content:
            return []
        
        # Extract functions/classes to test
        testable_items = self._extract_testable_items(content, file_path)
        
        if not testable_items:
            return []
        
        # Generate tests using LLM
        tests = []
        for item in testable_items[:5]:  # Limit for performance
            test_code = await self._generate_test_code(item, content)
            if test_code:
                test_file_path = self._get_test_file_path(file_path)
                tests.append({
                    "file_path": test_file_path,
                    "content": test_code,
                    "target": item.get("name"),
                    "type": item.get("type")
                })
        
        return tests
    
    def _extract_testable_items(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Extract functions and classes that should be tested"""
        import ast
        
        items = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Skip private functions and test functions
                    if not node.name.startswith("_") and "test" not in node.name.lower():
                        items.append({
                            "name": node.name,
                            "type": "function",
                            "line": node.lineno,
                            "args": [arg.arg for arg in node.args.args]
                        })
                elif isinstance(node, ast.ClassDef):
                    items.append({
                        "name": node.name,
                        "type": "class",
                        "line": node.lineno
                    })
        except:
            # Fallback: simple regex extraction
            import re
            pattern = r'def\s+(\w+)\s*\([^)]*\):'
            for match in re.finditer(pattern, content):
                func_name = match.group(1)
                if not func_name.startswith("_") and "test" not in func_name.lower():
                    items.append({
                        "name": func_name,
                        "type": "function",
                        "line": content[:match.start()].count('\n') + 1,
                        "args": []
                    })
        
        return items
    
    async def _generate_test_code(self, item: Dict[str, Any], source_code: str) -> str:
        """Generate test code for a function or class"""
        
        system_prompt = """You are a test generation expert. Generate comprehensive unit tests using pytest that:
1. Test all code paths
2. Include edge cases
3. Use proper assertions
4. Follow pytest best practices
5. Include fixtures if needed

Return ONLY the test code, no explanations."""
        
        item_type = item.get("type", "function")
        item_name = item.get("name", "")
        args = item.get("args", [])
        
        prompt = f"""Generate pytest unit tests for this {item_type}:

{item_type.upper()}: {item_name}
ARGUMENTS: {', '.join(args) if args else 'None'}

SOURCE CODE CONTEXT:
```python
{source_code[:2000]}  # Limit for token efficiency
```

Generate comprehensive tests for {item_name}. Include:
- Happy path tests
- Edge cases
- Error handling
- Boundary conditions

Return the test code:"""
        
        response = await self.call_llm(prompt, system_prompt)
        
        # Extract test code
        test_code = self._extract_test_code(response)
        
        # Add imports if needed
        if "import pytest" not in test_code:
            test_code = "import pytest\n\n" + test_code
        
        return test_code
    
    def _extract_test_code(self, response: str) -> str:
        """Extract test code from LLM response"""
        import re
        
        # Try to extract code block
        code_match = re.search(r'```python\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)
        
        code_match = re.search(r'```\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)
        
        return response.strip()
    
    def _get_test_file_path(self, file_path: str) -> str:
        """Get test file path for a source file"""
        # Convert src/file.py to tests/test_file.py
        import os
        base_name = os.path.basename(file_path)
        name_without_ext = os.path.splitext(base_name)[0]
        test_dir = "tests"
        return f"{test_dir}/test_{name_without_ext}.py"

