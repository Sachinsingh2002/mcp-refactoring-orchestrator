"""
Pattern Detector Agent - Finds duplicate code and inconsistent patterns
"""
from typing import Dict, Any, List
from utils.base_agent import BaseAgent
from mcp_servers.filesystem_mcp import FileSystemMCP
import hashlib


class PatternDetectorAgent(BaseAgent):
    """Detects duplicate code and inconsistent patterns"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Pattern Detector Agent",
            description="Detects duplicate code and inconsistent patterns",
            config=config
        )
        self.fs_mcp = FileSystemMCP()
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute pattern detection"""
        self.log("Starting pattern detection...")
        
        # Get codebase files
        codebase_path = context.get("codebase_path", "")
        files = self.fs_mcp.list_files(codebase_path, "*.py")
        
        if not files:
            return {
                "status": "error",
                "message": "No Python files found",
                "patterns": []
            }
        
        # Detect duplicates
        duplicates = await self._detect_duplicates(files)
        
        # Detect inconsistent patterns
        inconsistencies = await self._detect_inconsistencies(files)
        
        # Detect code patterns
        patterns = await self._detect_code_patterns(files)
        
        self.log(f"Found {len(duplicates)} duplicates and {len(inconsistencies)} inconsistencies")
        
        return {
            "status": "success",
            "duplicates": duplicates,
            "inconsistencies": inconsistencies,
            "patterns": patterns
        }
    
    async def _detect_duplicates(self, files: List[str]) -> List[Dict[str, Any]]:
        """Detect duplicate code blocks"""
        self.log("Detecting duplicate code...")
        
        # Read all files and create function signatures
        functions = {}
        for file_path in files:
            content = self.fs_mcp.read_file(file_path)
            if content:
                file_functions = self._extract_functions(content, file_path)
                for func in file_functions:
                    func_hash = self._hash_function(func["body"])
                    if func_hash in functions:
                        functions[func_hash].append({
                            "file": file_path,
                            "function": func["name"],
                            "line": func["line"]
                        })
                    else:
                        functions[func_hash] = [{
                            "file": file_path,
                            "function": func["name"],
                            "line": func["line"]
                        }]
        
        # Find duplicates (functions that appear in multiple places)
        duplicates = []
        for func_hash, locations in functions.items():
            if len(locations) > 1:
                duplicates.append({
                    "type": "duplicate_function",
                    "locations": locations,
                    "suggestion": "Extract to shared utility function"
                })
        
        return duplicates[:20]  # Limit results
    
    def _extract_functions(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Extract function definitions from code"""
        import ast
        functions = []
        
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    start_line = node.lineno
                    end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line
                    body_text = '\n'.join(content.split('\n')[start_line-1:end_line])
                    
                    functions.append({
                        "name": node.name,
                        "line": start_line,
                        "body": body_text,
                        "args": len(node.args.args)
                    })
        except:
            # Fallback: simple regex-based extraction
            import re
            pattern = r'def\s+(\w+)\s*\([^)]*\):'
            for match in re.finditer(pattern, content):
                functions.append({
                    "name": match.group(1),
                    "line": content[:match.start()].count('\n') + 1,
                    "body": match.group(0),
                    "args": 0
                })
        
        return functions
    
    def _hash_function(self, func_body: str) -> str:
        """Create hash of function body (normalized)"""
        # Normalize whitespace
        normalized = ' '.join(func_body.split())
        return hashlib.md5(normalized.encode()).hexdigest()
    
    async def _detect_inconsistencies(self, files: List[str]) -> List[Dict[str, Any]]:
        """Detect inconsistent coding patterns"""
        self.log("Detecting inconsistent patterns...")
        
        # Analyze naming conventions, import styles, etc.
        inconsistencies = []
        
        # Check import styles
        import_styles = {}
        for file_path in files[:20]:  # Limit for performance
            content = self.fs_mcp.read_file(file_path)
            if content:
                imports = self._extract_imports(content)
                for imp in imports:
                    style = "from_import" if "from" in imp else "direct_import"
                    if file_path not in import_styles:
                        import_styles[file_path] = []
                    import_styles[file_path].append(style)
        
        # Find inconsistencies
        for file_path, styles in import_styles.items():
            if len(set(styles)) > 1:
                inconsistencies.append({
                    "type": "inconsistent_import_style",
                    "file": file_path,
                    "suggestion": "Standardize import style across codebase"
                })
        
        return inconsistencies
    
    def _extract_imports(self, content: str) -> List[str]:
        """Extract import statements"""
        import re
        pattern = r'^(import|from)\s+.*'
        imports = []
        for line in content.split('\n'):
            match = re.match(pattern, line.strip())
            if match:
                imports.append(line.strip())
        return imports
    
    async def _detect_code_patterns(self, files: List[str]) -> List[Dict[str, Any]]:
        """Detect common code patterns that could be refactored"""
        self.log("Detecting code patterns...")
        
        patterns = []
        
        # Use LLM to identify patterns
        sample_files = files[:5]  # Analyze sample files
        file_contents = []
        for file_path in sample_files:
            content = self.fs_mcp.read_file(file_path)
            if content:
                file_contents.append(f"{file_path}:\n{content[:500]}")
        
        if file_contents:
            prompt = f"""Analyze these Python files and identify common patterns that could be refactored:

{chr(10).join(file_contents)}

Identify:
1. Repeated code patterns
2. Similar function structures
3. Common utility needs
4. Opportunities for abstraction

Return a JSON array of patterns."""
            
            system_prompt = "You are a code refactoring expert. Identify patterns that could be improved."
            response = await self.call_llm(prompt, system_prompt)
            
            # Parse patterns (simplified)
            import json
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                try:
                    patterns = json.loads(json_match.group())
                except:
                    pass
        
        return patterns

