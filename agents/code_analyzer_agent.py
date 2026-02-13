"""
Code Analyzer Agent - Analyzes codebase and identifies technical debt
"""
from typing import Dict, Any, List
from utils.base_agent import BaseAgent
from mcp_servers.filesystem_mcp import FileSystemMCP
from mcp_servers.github_mcp import GitHubMCP


class CodeAnalyzerAgent(BaseAgent):
    """Analyzes codebase and identifies code smells, anti-patterns, and technical debt"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Code Analyzer Agent",
            description="Analyzes codebase and identifies technical debt",
            config=config
        )
        self.fs_mcp = FileSystemMCP()
        self.github_mcp = GitHubMCP()
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute code analysis"""
        self.log("Starting code analysis...")
        
        # Get codebase files
        codebase_path = context.get("codebase_path", "")
        files = self.fs_mcp.list_files(codebase_path, "*.py")
        
        if not files:
            self.log("No Python files found", "WARNING")
            return {
                "status": "error",
                "message": "No Python files found",
                "issues": []
            }
        
        # Analyze each file
        all_issues = []
        codebase_summary = []
        
        for file_path in files[:50]:  # Limit to 50 files for demo
            self.log(f"Analyzing {file_path}...")
            content = self.fs_mcp.read_file(file_path)
            if content:
                issues = await self._analyze_file(file_path, content)
                all_issues.extend(issues)
                codebase_summary.append({
                    "file": file_path,
                    "lines": len(content.splitlines()),
                    "issues_count": len(issues)
                })
        
        # Generate summary
        summary = await self._generate_summary(all_issues, codebase_summary)
        
        self.log(f"Analysis complete. Found {len(all_issues)} issues")
        
        return {
            "status": "success",
            "issues": all_issues,
            "summary": summary,
            "files_analyzed": len(files),
            "codebase_summary": codebase_summary
        }
    
    async def _analyze_file(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Analyze a single file"""
        system_prompt = """You are a code quality expert. Analyze Python code and identify:
1. Code smells (long methods, too many parameters, etc.)
2. Anti-patterns (god objects, magic numbers, etc.)
3. Technical debt (duplicated code, complex logic, etc.)
4. Security issues (insecure functions, hardcoded secrets, etc.)
5. Performance issues (inefficient algorithms, etc.)

Return a JSON array of issues with: type, severity (high/medium/low), description, line_number, suggestion."""
        
        prompt = f"""Analyze this Python file for code quality issues:

File: {file_path}

```python
{content[:3000]}  # Limit content for token efficiency
```

Provide a JSON array of issues found."""
        
        response = await self.call_llm(prompt, system_prompt)
        
        # Parse response (simplified - in production, use proper JSON parsing)
        issues = self._parse_issues(response, file_path)
        return issues
    
    def _parse_issues(self, response: str, file_path: str) -> List[Dict[str, Any]]:
        """Parse LLM response into structured issues"""
        issues = []
        # Simplified parsing - in production, use proper JSON parsing
        import json
        import re
        
        # Try to extract JSON from response
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            try:
                issues = json.loads(json_match.group())
                for issue in issues:
                    issue["file"] = file_path
            except:
                pass
        
        # Fallback: create issues from text
        if not issues:
            lines = response.split("\n")
            for i, line in enumerate(lines):
                if any(keyword in line.lower() for keyword in ["smell", "debt", "issue", "problem", "bug"]):
                    issues.append({
                        "file": file_path,
                        "type": "code_smell",
                        "severity": "medium",
                        "description": line.strip(),
                        "line_number": i + 1,
                        "suggestion": "Review and refactor"
                    })
        
        return issues[:10]  # Limit issues per file
    
    async def _generate_summary(self, issues: List[Dict[str, Any]], codebase_summary: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate analysis summary"""
        high_severity = [i for i in issues if i.get("severity") == "high"]
        medium_severity = [i for i in issues if i.get("severity") == "medium"]
        low_severity = [i for i in issues if i.get("severity") == "low"]
        
        issue_types = {}
        for issue in issues:
            issue_type = issue.get("type", "unknown")
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        return {
            "total_issues": len(issues),
            "high_severity": len(high_severity),
            "medium_severity": len(medium_severity),
            "low_severity": len(low_severity),
            "issue_types": issue_types,
            "files_analyzed": len(codebase_summary),
            "total_lines": sum(f.get("lines", 0) for f in codebase_summary)
        }

