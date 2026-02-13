"""
Test script to verify project setup
"""
import sys
import os

def test_imports():
    """Test if all imports work"""
    print("Testing imports...")
    
    try:
        from agents import CodeAnalyzerAgent
        print("✅ Agents imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agents: {e}")
        return False
    
    try:
        from mcp_servers import GitHubMCP, FileSystemMCP, GitMCP
        print("✅ MCP servers imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import MCP servers: {e}")
        return False
    
    try:
        from orchestrator import RefactoringOrchestrator
        print("✅ Orchestrator imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import orchestrator: {e}")
        return False
    
    return True

def test_config():
    """Test if config file exists"""
    print("\nTesting configuration...")
    
    config_path = "config/agent_config.yaml"
    if os.path.exists(config_path):
        print(f"✅ Config file exists: {config_path}")
        return True
    else:
        print(f"❌ Config file not found: {config_path}")
        return False

def test_demo_codebase():
    """Test if demo codebase exists"""
    print("\nTesting demo codebase...")
    
    demo_path = "workspace/demo_project/main.py"
    if os.path.exists(demo_path):
        print(f"✅ Demo codebase exists: {demo_path}")
        return True
    else:
        print(f"⚠️  Demo codebase not found: {demo_path}")
        print("   (This is okay, you can create your own)")
        return True

def test_directories():
    """Test if required directories exist"""
    print("\nTesting directories...")
    
    dirs = ["workspace", "output", "logs", "tests"]
    all_exist = True
    
    for dir_name in dirs:
        if os.path.exists(dir_name):
            print(f"✅ Directory exists: {dir_name}")
        else:
            print(f"⚠️  Directory missing: {dir_name} (will be created on first run)")
            os.makedirs(dir_name, exist_ok=True)
    
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Testing Project Setup")
    print("=" * 60)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Config", test_config()))
    results.append(("Demo Codebase", test_demo_codebase()))
    results.append(("Directories", test_directories()))
    
    print("\n" + "=" * 60)
    print("📊 Test Results")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ All tests passed! Project is ready to run.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure .env file with your API keys")
        print("3. Run: python main.py --codebase-path demo_project --no-approval")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("\nTo fix:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Make sure all files are in place")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

