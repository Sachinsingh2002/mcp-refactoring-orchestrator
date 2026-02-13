"""
Safety Validator Agent - Validates changes and manages rollback
"""
from typing import Dict, Any, List
from utils.base_agent import BaseAgent
from mcp_servers.filesystem_mcp import FileSystemMCP
from mcp_servers.git_mcp import GitMCP
import subprocess
import os


class SafetyValidatorAgent(BaseAgent):
    """Validates refactoring changes and manages rollback"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name="Safety Validator Agent",
            description="Validates changes and manages rollback",
            config=config
        )
        self.fs_mcp = FileSystemMCP()
        self.git_mcp = GitMCP()
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute safety validation"""
        self.log("Starting safety validation...")
        
        # Get transformation and test results
        transformation_results = context.get("transformation_results", {})
        test_results = context.get("test_results", {})
        
        changed_files = transformation_results.get("changes", [])
        test_files = test_results.get("test_files", [])
        
        # Run validation checks
        validation_results = {
            "syntax_check": await self._check_syntax(changed_files),
            "test_execution": await self._run_tests(test_files),
            "git_status": self.git_mcp.get_status(),
            "file_integrity": await self._check_file_integrity(changed_files)
        }
        
        # Determine overall status
        all_passed = all([
            validation_results["syntax_check"]["passed"],
            validation_results["test_execution"]["passed"],
            validation_results["file_integrity"]["passed"]
        ])
        
        # Rollback if validation failed
        if not all_passed and context.get("rollback_on_failure", True):
            self.log("Validation failed, rolling back changes...")
            rollback_result = await self._rollback_changes(changed_files)
            validation_results["rollback"] = rollback_result
        
        status = "success" if all_passed else "failed"
        self.log(f"Validation {status}")
        
        return {
            "status": status,
            "validation_results": validation_results,
            "all_passed": all_passed,
            "recommendation": "merge" if all_passed else "review_required"
        }
    
    async def _check_syntax(self, changed_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check Python syntax of changed files"""
        self.log("Checking syntax...")
        
        syntax_errors = []
        for change in changed_files:
            files = change.get("files", [])
            for file_path in files:
                if file_path.endswith(".py"):
                    content = self.fs_mcp.read_file(file_path)
                    if content:
                        try:
                            compile(content, file_path, "exec")
                        except SyntaxError as e:
                            syntax_errors.append({
                                "file": file_path,
                                "error": str(e),
                                "line": e.lineno
                            })
        
        passed = len(syntax_errors) == 0
        return {
            "passed": passed,
            "errors": syntax_errors,
            "files_checked": len([f for change in changed_files for f in change.get("files", [])])
        }
    
    async def _run_tests(self, test_files: List[str]) -> Dict[str, Any]:
        """Run generated tests"""
        self.log("Running tests...")
        
        if not test_files:
            return {
                "passed": True,
                "message": "No tests to run",
                "tests_run": 0,
                "tests_passed": 0,
                "tests_failed": 0
            }
        
        # Try to run pytest
        workspace_dir = os.getenv("WORKSPACE_DIR", "./workspace")
        test_results = {
            "tests_run": 0,
            "tests_passed": 0,
            "tests_failed": 0,
            "errors": []
        }
        
        try:
            # Change to workspace directory
            os.chdir(workspace_dir)
            
            # Run pytest
            result = subprocess.run(
                ["pytest", "tests/", "-v"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Parse pytest output
            output = result.stdout + result.stderr
            test_results["tests_run"] = output.count("PASSED") + output.count("FAILED")
            test_results["tests_passed"] = output.count("PASSED")
            test_results["tests_failed"] = output.count("FAILED")
            test_results["errors"] = [line for line in output.split("\n") if "ERROR" in line or "FAILED" in line]
            
        except subprocess.TimeoutExpired:
            test_results["errors"].append("Test execution timed out")
        except FileNotFoundError:
            test_results["errors"].append("pytest not found - install with: pip install pytest")
        except Exception as e:
            test_results["errors"].append(f"Error running tests: {str(e)}")
        
        passed = test_results["tests_failed"] == 0 and len(test_results["errors"]) == 0
        
        return {
            "passed": passed,
            **test_results
        }
    
    async def _check_file_integrity(self, changed_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check file integrity (can be read, valid format, etc.)"""
        self.log("Checking file integrity...")
        
        integrity_issues = []
        for change in changed_files:
            files = change.get("files", [])
            for file_path in files:
                # Check if file exists and is readable
                if not self.fs_mcp.file_exists(file_path):
                    integrity_issues.append({
                        "file": file_path,
                        "issue": "File does not exist"
                    })
                    continue
                
                # Check if file has content
                content = self.fs_mcp.read_file(file_path)
                if not content or len(content.strip()) == 0:
                    integrity_issues.append({
                        "file": file_path,
                        "issue": "File is empty"
                    })
        
        passed = len(integrity_issues) == 0
        return {
            "passed": passed,
            "issues": integrity_issues,
            "files_checked": len([f for change in changed_files for f in change.get("files", [])])
        }
    
    async def _rollback_changes(self, changed_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Rollback changes if validation failed"""
        self.log("Rolling back changes...")
        
        rolled_back = []
        failed = []
        
        for change in changed_files:
            files = change.get("files", [])
            for file_path in files:
                # Try to restore from backup
                if self.fs_mcp.restore_backup(file_path):
                    rolled_back.append(file_path)
                else:
                    # Try git rollback
                    if self.git_mcp.rollback_changes(file_path):
                        rolled_back.append(file_path)
                    else:
                        failed.append(file_path)
        
        return {
            "status": "success" if len(failed) == 0 else "partial",
            "rolled_back": rolled_back,
            "failed": failed,
            "total": len(rolled_back) + len(failed)
        }

