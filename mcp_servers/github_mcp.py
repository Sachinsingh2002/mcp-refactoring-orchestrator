"""
GitHub MCP Server Integration
"""
import os
import aiohttp
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


class GitHubMCP:
    """GitHub MCP server client"""
    
    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.repo = os.getenv("GITHUB_REPO", "")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    async def get_repo_contents(self, path: str = "") -> List[Dict[str, Any]]:
        """Get repository contents"""
        if not self.repo:
            return []
        
        url = f"{self.base_url}/repos/{self.repo}/contents/{path}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                return []
    
    async def get_file_content(self, path: str) -> Optional[str]:
        """Get file content from repository"""
        if not self.repo:
            return None
        
        url = f"{self.base_url}/repos/{self.repo}/contents/{path}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    data = await response.json()
                    import base64
                    return base64.b64decode(data["content"]).decode("utf-8")
                return None
    
    async def get_recent_commits(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent commits"""
        if not self.repo:
            return []
        
        url = f"{self.base_url}/repos/{self.repo}/commits?per_page={limit}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                return []
    
    async def create_branch(self, branch_name: str, from_branch: str = "main") -> bool:
        """Create a new branch"""
        if not self.repo:
            return False
        
        # Get SHA of base branch
        url = f"{self.base_url}/repos/{self.repo}/git/refs/heads/{from_branch}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status != 200:
                    return False
                data = await response.json()
                sha = data["object"]["sha"]
        
        # Create new branch
        url = f"{self.base_url}/repos/{self.repo}/git/refs"
        payload = {
            "ref": f"refs/heads/{branch_name}",
            "sha": sha
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as response:
                return response.status == 201
    
    async def create_pull_request(self, title: str, body: str, head: str, base: str = "main") -> Optional[Dict[str, Any]]:
        """Create a pull request"""
        if not self.repo:
            return None
        
        url = f"{self.base_url}/repos/{self.repo}/pulls"
        payload = {
            "title": title,
            "body": body,
            "head": head,
            "base": base
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as response:
                if response.status == 201:
                    return await response.json()
                return None
    
    async def get_pull_requests(self, state: str = "open") -> List[Dict[str, Any]]:
        """Get pull requests"""
        if not self.repo:
            return []
        
        url = f"{self.base_url}/repos/{self.repo}/pulls?state={state}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                return []

