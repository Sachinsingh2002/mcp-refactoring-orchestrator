"""
Main Entry Point for AI-Powered Codebase Refactoring Orchestrator
"""
import asyncio
import argparse
import json
from pathlib import Path
from orchestrator import RefactoringOrchestrator
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_banner():
    """Print welcome banner"""
    banner = """
    🤖 AI-Powered Codebase Refactoring Orchestrator
    ================================================
    
    Automatically analyzes, plans, and executes code refactoring
    using multi-agent orchestration powered by Archestra MCP.
    """
    console.print(Panel(banner, style="bold blue"))


def print_results(results: dict):
    """Print orchestration results"""
    console.print("\n" + "="*60)
    console.print("[bold green]Refactoring Results[/bold green]")
    console.print("="*60)
    
    # Summary table
    table = Table(title="Workflow Summary")
    table.add_column("Phase", style="cyan")
    table.add_column("Status", style="magenta")
    table.add_column("Details", style="yellow")
    
    for phase in results.get("workflow", []):
        phase_name = phase.get("phase", "unknown")
        phase_results = phase.get("results", {})
        
        if isinstance(phase_results, dict):
            status = phase_results.get("status", "unknown")
            if phase_name == "analysis":
                code_analysis = phase_results.get("code_analysis", {})
                issues = code_analysis.get("issues", [])
                details = f"Found {len(issues)} issues"
            elif phase_name == "planning":
                plan = phase_results.get("refactoring_plan", {})
                tasks = plan.get("total_tasks", 0)
                details = f"{tasks} tasks planned"
            elif phase_name == "transformation":
                trans = phase_results.get("transformation_results", {})
                files = trans.get("files_changed", 0)
                details = f"{files} files changed"
            elif phase_name == "validation":
                val = phase_results.get("validation_results", {})
                passed = val.get("all_passed", False)
                details = "✅ Passed" if passed else "❌ Failed"
            else:
                details = "Completed"
        else:
            status = "completed"
            details = "N/A"
        
        table.add_row(phase_name, status, details)
    
    console.print(table)
    
    # Final status
    final_status = results.get("status", "unknown")
    if final_status == "success":
        console.print("\n[bold green]✅ Refactoring completed successfully![/bold green]")
    elif final_status == "pending_approval":
        console.print("\n[bold yellow]⏸️  Refactoring pending approval[/bold yellow]")
    elif final_status == "failed":
        console.print("\n[bold red]❌ Refactoring validation failed[/bold red]")
    else:
        console.print(f"\n[bold red]❌ Status: {final_status}[/bold red]")


async def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="AI-Powered Codebase Refactoring Orchestrator"
    )
    parser.add_argument(
        "--codebase-path",
        type=str,
        default="",
        help="Path to codebase directory (relative to workspace)"
    )
    parser.add_argument(
        "--no-approval",
        action="store_true",
        help="Skip approval requirement (use with caution)"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/agent_config.yaml",
        help="Path to agent configuration file"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/results.json",
        help="Path to save results JSON"
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Initialize orchestrator
    console.print("[cyan]Initializing orchestrator...[/cyan]")
    orchestrator = RefactoringOrchestrator(config_path=args.config)
    
    # Execute refactoring
    require_approval = not args.no_approval
    results = await orchestrator.execute_refactoring(
        codebase_path=args.codebase_path,
        require_approval=require_approval
    )
    
    # Handle approval if needed
    if results.get("status") == "pending_approval":
        console.print("\n[bold yellow]Refactoring plan requires approval.[/bold yellow]")
        response = input("Approve and continue? (yes/no): ")
        if response.lower() in ["yes", "y"]:
            orchestrator.approve_refactoring()
            # Continue with transformation
            console.print("[cyan]Continuing with transformation...[/cyan]")
            transformation_results = await orchestrator._run_transformation_phase()
            results["workflow"].append({
                "phase": "transformation",
                "results": transformation_results
            })
            orchestrator.context.update(transformation_results)
            
            # Continue with test generation
            test_results = await orchestrator._run_test_generation_phase()
            results["workflow"].append({
                "phase": "test_generation",
                "results": test_results
            })
            orchestrator.context.update(test_results)
            
            # Continue with validation
            validation_results = await orchestrator._run_validation_phase()
            results["workflow"].append({
                "phase": "validation",
                "results": validation_results
            })
            
            if validation_results.get("all_passed", False):
                results["status"] = "success"
            else:
                results["status"] = "failed"
        else:
            console.print("[yellow]Refactoring cancelled by user.[/yellow]")
            results["status"] = "cancelled"
    
    # Print results
    print_results(results)
    
    # Save results
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    console.print(f"\n[green]Results saved to: {output_path}[/green]")


if __name__ == "__main__":
    asyncio.run(main())

