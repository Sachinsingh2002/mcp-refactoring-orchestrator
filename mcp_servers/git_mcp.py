"""
Git MCP Server Integration
"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from git import Repo, GitCommandError
from dotenv import load_dotenv

load_dotenv()


class GitMCP:
    """Git MCP server client"""
    
    def __init__(self):
        self.workspace_dir = Path(os.getenv("WORKSPACE_DIR", "./workspace"))
        self.repo: Optional[Repo] = None
        self._init_repo()
    
    def _init_repo(self):
        """Initialize git repository"""
        try:
            if (self.workspace_dir / ".git").exists():
                self.repo = Repo(self.workspace_dir)
            else:
                self.repo = Repo.init(self.workspace_dir)
        except Exception as e:
            print(f"Error initializing git repo: {e}")
            self.repo = None
    
    def create_branch(self, branch_name: str) -> bool:
        """Create a new branch"""
        if not self.repo:
            return False
        
        try:
            self.repo.git.checkout("-b", branch_name)
            return True
        except GitCommandError as e:
            print(f"Error creating branch: {e}")
            return False
    
    def checkout_branch(self, branch_name: str) -> bool:
        """Checkout a branch"""
        if not self.repo:
            return False
        
        try:
            self.repo.git.checkout(branch_name)
            return True
        except GitCommandError as e:
            print(f"Error checking out branch: {e}")
            return False
    
    def commit_changes(self, message: str, files: List[str] = None) -> bool:
        """Commit changes"""
        if not self.repo:
            return False
        
        try:
            if files:
                self.repo.index.add(files)
            else:
                self.repo.index.add(["*"])
            
            self.repo.index.commit(message)
            return True
        except GitCommandError as e:
            print(f"Error committing: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get git status"""
        if not self.repo:
            return {"status": "no_repo"}
        
        try:
            return {
                "status": "clean" if not self.repo.is_dirty() else "dirty",
                "branch": self.repo.active_branch.name,
                "modified_files": [item.a_path for item in self.repo.index.diff(None)],
                "untracked_files": self.repo.untracked_files
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def rollback_changes(self, file_path: str = None) -> bool:
        """Rollback changes"""
        if not self.repo:
            return False
        
        try:
            if file_path:
                self.repo.git.checkout("--", file_path)
            else:
                self.repo.git.checkout("--", ".")
            return True
        except GitCommandError as e:
            print(f"Error rolling back: {e}")
            return False
    
    def get_diff(self, file_path: str = None) -> str:
        """Get diff of changes"""
        if not self.repo:
            return ""
        
        try:
            if file_path:
                return self.repo.git.diff(file_path)
            else:
                return self.repo.git.diff()
        except GitCommandError as e:
            return f"Error getting diff: {e}"

