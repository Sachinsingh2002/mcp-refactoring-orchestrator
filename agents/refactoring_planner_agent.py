"""
Refactoring Planner Agent - Creates safe refactoring plans
"""
from typing import Dict, Any, List
import json
from utils.base_agent import BaseAgent


class RefactoringPlannerAgent(BaseAgent):
    """Creates safe refactoring plans based on analysis results"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Refactoring Planner Agent",
            description="Creates safe refactoring plans",
            config=config
        )
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute refactoring planning"""
        self.log("Creating refactoring plan...")
        
        # Get analysis results from previous agents
        code_analysis = context.get("code_analysis", {})
        pattern_detection = context.get("pattern_detection", {})
        
        issues = code_analysis.get("issues", [])
        duplicates = pattern_detection.get("duplicates", [])
        inconsistencies = pattern_detection.get("inconsistencies", [])
        
        # Create refactoring plan
        plan = await self._create_refactoring_plan(issues, duplicates, inconsistencies)
        
        # Prioritize refactoring tasks
        prioritized_plan = await self._prioritize_plan(plan)
        
        # Estimate effort and risk
        estimates = await self._estimate_effort_and_risk(prioritized_plan)
        
        self.log(f"Created plan with {len(prioritized_plan)} refactoring tasks")
        
        return {
            "status": "success",
            "plan": prioritized_plan,
            "estimates": estimates,
            "total_tasks": len(prioritized_plan)
        }
    
    async def _create_refactoring_plan(self, issues: List[Dict[str, Any]], 
                                      duplicates: List[Dict[str, Any]], 
                                      inconsistencies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Create refactoring plan from issues.

        To keep the project reliable and cheap to run (especially during a hackathon),
        we generate a heuristic, rule-based plan instead of relying on an LLM here.
        """
        # Group issues by file
        plan: List[Dict[str, Any]] = []
        issues_by_file: Dict[str, List[Dict[str, Any]]] = {}
        for issue in issues:
            file = issue.get("file", "unknown")
            issues_by_file.setdefault(file, []).append(issue)

        # Create one task per file, summarizing its issues
        for file, file_issues in issues_by_file.items():
            descriptions = [i.get("description", "") for i in file_issues]
            high_count = sum(1 for i in file_issues if i.get("severity") == "high")
            medium_count = sum(1 for i in file_issues if i.get("severity") == "medium")

            task_desc = f"Refactor {file}: {high_count} high and {medium_count} medium severity issues."
            strategy_parts = []

            # Add strategy hints based on issue types
            for i in file_issues:
                desc = i.get("description", "").lower()
                if "duplicate" in desc:
                    strategy_parts.append("Extract shared logic into a single reusable function.")
                if "long method" in desc:
                    strategy_parts.append("Split long functions into smaller, focused helpers.")
                if "magic numbers" in desc:
                    strategy_parts.append("Replace magic numbers with well-named constants.")
                if "string concatenation" in desc or "f-strings" in desc:
                    strategy_parts.append("Replace string concatenation with f-strings.")
                if "too many parameters" in desc:
                    strategy_parts.append("Introduce a config/dataclass to group parameters.")
                if "god object" in desc:
                    strategy_parts.append("Split the class into multiple single-responsibility classes.")

            strategy_parts = list(dict.fromkeys(strategy_parts))  # de-duplicate

            plan.append({
                "description": task_desc,
                "files": [file],
                "priority": "high" if high_count > 0 else "medium",
                "strategy": " ".join(strategy_parts) or "Refactor for readability, maintainability, and single responsibility.",
                "safety_measures": [
                    "Work in a separate git branch.",
                    "Run existing and newly generated tests.",
                    "Keep behavior identical while improving structure."
                ],
                "risk": "medium" if high_count > 0 else "low",
                "effort": "medium" if len(file_issues) <= 5 else "high"
            })

        # Add tasks for duplicates and inconsistencies that may span multiple files
        for dup in duplicates:
            locations = dup.get("locations", [])
            files = sorted({loc.get("file") for loc in locations if loc.get("file")})
            if not files:
                continue
            plan.append({
                "description": f"Remove duplicate code across {len(files)} files.",
                "files": files,
                "priority": "high",
                "strategy": "Extract shared logic into a common module and reuse it.",
                "safety_measures": [
                    "Ensure extracted function has comprehensive tests.",
                    "Keep original behavior identical."
                ],
                "risk": "high",
                "effort": "high"
            })

        for inc in inconsistencies:
            file = inc.get("file", "unknown")
            inc_type = inc.get("type", "inconsistency")
            plan.append({
                "description": f"Fix {inc_type} in {file}.",
                "files": [file],
                "priority": "medium",
                "strategy": "Standardize coding style and patterns across the file/project.",
                "safety_measures": [
                    "Only change style, not behavior.",
                    "Run tests after changes."
                ],
                "risk": "low",
                "effort": "low"
            })

        return plan
    
    def _summarize_issues(self, issues: List[Dict[str, Any]]) -> str:
        """Summarize issues for LLM"""
        summary = []
        for issue in issues:
            summary.append(f"- {issue.get('type', 'unknown')} in {issue.get('file', 'unknown')}: {issue.get('description', '')}")
        return "\n".join(summary[:20])
    
    def _summarize_duplicates(self, duplicates: List[Dict[str, Any]]) -> str:
        """Summarize duplicates for LLM"""
        summary = []
        for dup in duplicates:
            locations = dup.get("locations", [])
            summary.append(f"- Duplicate code in {len(locations)} locations: {[loc.get('file') for loc in locations]}")
        return "\n".join(summary[:10])
    
    def _summarize_inconsistencies(self, inconsistencies: List[Dict[str, Any]]) -> str:
        """Summarize inconsistencies for LLM"""
        summary = []
        for inc in inconsistencies:
            summary.append(f"- {inc.get('type', 'unknown')} in {inc.get('file', 'unknown')}")
        return "\n".join(summary[:10])
    
    def _parse_plan(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response into refactoring plan"""
        import json
        import re
        
        # Try to extract JSON
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        # Fallback: create plan from text
        plan = []
        lines = response.split("\n")
        current_task = None
        
        for line in lines:
            if line.strip().startswith(("Task", "1.", "2.", "3.", "-")):
                if current_task:
                    plan.append(current_task)
                current_task = {
                    "description": line.strip(),
                    "priority": "medium",
                    "files": [],
                    "strategy": "",
                    "safety_measures": []
                }
            elif current_task and line.strip():
                if "file" in line.lower() or ".py" in line:
                    current_task["files"].append(line.strip())
                elif "strategy" in line.lower() or "approach" in line.lower():
                    current_task["strategy"] = line.strip()
        
        if current_task:
            plan.append(current_task)
        
        return plan[:10]  # Limit plan size
    
    async def _prioritize_plan(self, plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize refactoring tasks (rule-based, no LLM)."""
        if not plan:
            return []

        priority_order = {"high": 3, "medium": 2, "low": 1}

        # Ensure each task has a priority
        for task in plan:
            if "priority" not in task:
                task["priority"] = "medium"

        plan.sort(
            key=lambda x: priority_order.get(x.get("priority", "medium"), 2),
            reverse=True,
        )
        return plan
    
    async def _estimate_effort_and_risk(self, plan: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Estimate effort and risk for refactoring plan"""
        
        total_tasks = len(plan)
        high_risk = sum(1 for task in plan if task.get("risk", "medium") == "high")
        high_effort = sum(1 for task in plan if task.get("effort", "medium") == "high")
        
        # Estimate time (simplified)
        effort_hours = {
            "high": 4,
            "medium": 2,
            "low": 1
        }
        
        total_hours = sum(effort_hours.get(task.get("effort", "medium"), 2) for task in plan)
        
        return {
            "total_tasks": total_tasks,
            "estimated_hours": total_hours,
            "high_risk_tasks": high_risk,
            "high_effort_tasks": high_effort,
            "recommendation": "proceed" if high_risk < total_tasks * 0.3 else "review_required"
        }

