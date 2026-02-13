"""
File System MCP Server Integration
"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


class FileSystemMCP:
    """File System MCP server client"""
    
    def __init__(self):
        self.workspace_dir = Path(os.getenv("WORKSPACE_DIR", "./workspace"))
        self.output_dir = Path(os.getenv("OUTPUT_DIR", "./output"))
        self.workspace_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
    
    def read_file(self, file_path: str) -> Optional[str]:
        """Read file content"""
        path = self.workspace_dir / file_path
        if path.exists() and path.is_file():
            return path.read_text(encoding="utf-8")
        return None
    
    def write_file(self, file_path: str, content: str) -> bool:
        """Write file content"""
        try:
            path = self.workspace_dir / file_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return True
        except Exception as e:
            print(f"Error writing file: {e}")
            return False
    
    def list_files(self, directory: str = "", pattern: str = "*.py") -> List[str]:
        """List files in directory"""
        dir_path = self.workspace_dir / directory
        if not dir_path.exists():
            return []
        
        files = []
        for file_path in dir_path.rglob(pattern):
            relative_path = file_path.relative_to(self.workspace_dir)
            files.append(str(relative_path))
        return files
    
    def file_exists(self, file_path: str) -> bool:
        """Check if file exists"""
        path = self.workspace_dir / file_path
        return path.exists() and path.is_file()
    
    def create_backup(self, file_path: str) -> bool:
        """Create backup of file"""
        content = self.read_file(file_path)
        if content:
            backup_path = self.output_dir / f"{file_path}.backup"
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            backup_path.write_text(content, encoding="utf-8")
            return True
        return False
    
    def restore_backup(self, file_path: str) -> bool:
        """Restore file from backup"""
        backup_path = self.output_dir / f"{file_path}.backup"
        if backup_path.exists():
            content = backup_path.read_text(encoding="utf-8")
            return self.write_file(file_path, content)
        return False
    
    def get_file_stats(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Get file statistics"""
        path = self.workspace_dir / file_path
        if path.exists() and path.is_file():
            stat = path.stat()
            return {
                "size": stat.st_size,
                "modified": stat.st_mtime,
                "lines": len(path.read_text(encoding="utf-8").splitlines())
            }
        return None

