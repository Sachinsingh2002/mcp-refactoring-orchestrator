"""
Refactoring Orchestrator - Coordinates all refactoring agents
"""
from typing import Dict, Any, List, Optional
import asyncio
import uuid
from datetime import datetime
import yaml
from pathlib import Path

from agents import (
    CodeAnalyzerAgent,
    PatternDetectorAgent,
    RefactoringPlannerAgent,
    CodeTransformerAgent,
    TestGeneratorAgent,
    SafetyValidatorAgent
)


class RefactoringOrchestrator:
    """Orchestrates the refactoring workflow"""
    
    def __init__(self, config_path: str = "config/agent_config.yaml"):
        """Initialize orchestrator with configuration"""
        self.config = self._load_config(config_path)
        self.agents = self._initialize_agents()
        self.context: Dict[str, Any] = {}
        self.run_id = str(uuid.uuid4())[:8]
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}
    
    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize all agents"""
        agent_configs = self.config.get("agents", {})
        
        return {
            "code_analyzer": CodeAnalyzerAgent(agent_configs.get("code_analyzer", {})),
            "pattern_detector": PatternDetectorAgent(agent_configs.get("pattern_detector", {})),
            "refactoring_planner": RefactoringPlannerAgent(agent_configs.get("refactoring_planner", {})),
            "code_transformer": CodeTransformerAgent(agent_configs.get("code_transformer", {})),
            "test_generator": TestGeneratorAgent(agent_configs.get("test_generator", {})),
            "safety_validator": SafetyValidatorAgent(agent_configs.get("safety_validator", {}))
        }
    
    async def execute_refactoring(self, codebase_path: str = "", require_approval: bool = True) -> Dict[str, Any]:
        """Execute the complete refactoring workflow"""
        print(f"\n{'='*60}")
        print(f"🚀 Starting Refactoring Orchestration (Run ID: {self.run_id})")
        print(f"{'='*60}\n")
        
        # Initialize context
        self.context = {
            "run_id": self.run_id,
            "codebase_path": codebase_path,
            "started_at": datetime.now().isoformat(),
            "approved": not require_approval
        }
        
        results = {
            "run_id": self.run_id,
            "started_at": self.context["started_at"],
            "workflow": []
        }
        
        try:
            # Phase 1: Analysis (Parallel)
            print("📊 Phase 1: Code Analysis")
            print("-" * 60)
            analysis_results = await self._run_analysis_phase()
            results["workflow"].append({
                "phase": "analysis",
                "results": analysis_results
            })
            self.context.update(analysis_results)
            
            # Phase 2: Planning
            print("\n📋 Phase 2: Refactoring Planning")
            print("-" * 60)
            planning_results = await self._run_planning_phase()
            results["workflow"].append({
                "phase": "planning",
                "results": planning_results
            })
            self.context.update(planning_results)
            
            # Check if approval is required
            if require_approval and not self.context.get("approved", False):
                print("\n⏸️  Refactoring plan requires approval")
                print("-" * 60)
                plan = planning_results.get("refactoring_plan", {})
                print(f"Tasks planned: {plan.get('total_tasks', 0)}")
                print(f"Estimated hours: {plan.get('estimates', {}).get('estimated_hours', 0)}")
                print("\nTo approve, set context['approved'] = True and continue")
                results["status"] = "pending_approval"
                results["workflow"].append({
                    "phase": "approval",
                    "status": "pending"
                })
                return results
            
            # Phase 3: Transformation
            print("\n🔧 Phase 3: Code Transformation")
            print("-" * 60)
            transformation_results = await self._run_transformation_phase()
            results["workflow"].append({
                "phase": "transformation",
                "results": transformation_results
            })
            self.context.update(transformation_results)
            
            # Phase 4: Test Generation
            print("\n🧪 Phase 4: Test Generation")
            print("-" * 60)
            test_results = await self._run_test_generation_phase()
            results["workflow"].append({
                "phase": "test_generation",
                "results": test_results
            })
            self.context.update(test_results)
            
            # Phase 5: Validation
            print("\n✅ Phase 5: Safety Validation")
            print("-" * 60)
            validation_results = await self._run_validation_phase()
            results["workflow"].append({
                "phase": "validation",
                "results": validation_results
            })
            self.context.update(validation_results)
            
            # Final status
            if validation_results.get("all_passed", False):
                results["status"] = "success"
                print("\n✅ Refactoring completed successfully!")
            else:
                results["status"] = "failed"
                print("\n❌ Refactoring validation failed")
            
        except Exception as e:
            print(f"\n❌ Error during orchestration: {e}")
            results["status"] = "error"
            results["error"] = str(e)
        
        results["completed_at"] = datetime.now().isoformat()
        return results
    
    async def _run_analysis_phase(self) -> Dict[str, Any]:
        """Run analysis phase (parallel execution)"""
        # Run code analyzer and pattern detector in parallel
        code_analyzer_task = self.agents["code_analyzer"].execute(self.context)
        pattern_detector_task = self.agents["pattern_detector"].execute(self.context)
        
        code_analysis, pattern_detection = await asyncio.gather(
            code_analyzer_task,
            pattern_detector_task
        )
        
        return {
            "code_analysis": code_analysis,
            "pattern_detection": pattern_detection
        }
    
    async def _run_planning_phase(self) -> Dict[str, Any]:
        """Run planning phase"""
        planner_result = await self.agents["refactoring_planner"].execute(self.context)
        
        return {
            "refactoring_plan": planner_result
        }
    
    async def _run_transformation_phase(self) -> Dict[str, Any]:
        """Run transformation phase"""
        transformer_result = await self.agents["code_transformer"].execute(self.context)
        
        # Check if approval is still needed
        if transformer_result.get("status") == "pending_approval":
            return transformer_result
        
        return {
            "transformation_results": transformer_result
        }
    
    async def _run_test_generation_phase(self) -> Dict[str, Any]:
        """Run test generation phase"""
        test_generator_result = await self.agents["test_generator"].execute(self.context)
        
        return {
            "test_results": test_generator_result
        }
    
    async def _run_validation_phase(self) -> Dict[str, Any]:
        """Run validation phase"""
        validator_result = await self.agents["safety_validator"].execute(self.context)
        
        return {
            "validation_results": validator_result
        }
    
    def approve_refactoring(self):
        """Approve refactoring to proceed"""
        self.context["approved"] = True
        print("✅ Refactoring approved")
    
    def get_context(self) -> Dict[str, Any]:
        """Get current context"""
        return self.context.copy()
    
    def update_context(self, updates: Dict[str, Any]):
        """Update context"""
        self.context.update(updates)

