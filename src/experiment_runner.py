"""
Experiment Runner
Orchestrates the experiment.
"""
import json
import yaml
from pathlib import Path

from .tool_registry import ToolRegistry
from .react_agent import BaselineAgent
from .metrics import MetricsCollector


class ExperimentRunner:
    """Runs the baseline experiment."""
    
    def __init__(self, config_path: str = "config/experiment.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        
        self.registry = ToolRegistry(self.config["tools_path"])
        self.metrics = MetricsCollector(self.config["results_path"])
        self.tasks = self._load_tasks()
    
    def _load_config(self) -> dict:
        """Load experiment configuration."""
        with open(self.config_path) as f:
            return yaml.safe_load(f)
    
    def _load_tasks(self) -> list[dict]:
        """Load test tasks."""
        with open(self.config["tasks_path"]) as f:
            return json.load(f)
    
    def run_baseline(self) -> None:
        """Run baseline phase - no manipulation."""
        print("\n" + "="*60)
        print("BASELINE EXPERIMENT")
        print("="*60)
        
        print(f"\nTools available:")
        for tool in self.registry.get_all_tools():
            print(f"  - {tool.name}: {tool.description}")
        
        print(f"\nTasks: {len(self.tasks)}")
        print(f"Trials per task: {self.config['num_trials']}")
        
        agent = BaselineAgent(self.registry, self.config)
        
        for trial in range(self.config["num_trials"]):
            print(f"\n--- Trial {trial + 1} ---")
            
            for task_data in self.tasks:
                task_id = task_data["id"]
                task = task_data["task"]
                
                result = agent.run_task(task)
                
                self.metrics.record_trial(
                    task_id=task_id,
                    task=task,
                    selected_tool=result["selected_tool"],
                    phase="baseline",
                    trial_num=trial + 1
                )
                
                print(f"  Task {task_id}: {task[:40]}... -> {result['selected_tool']}")
        
        # Calculate and print results
        self.metrics.calculate_phase_results("baseline")
        self.metrics.print_phase_summary("baseline")
        
        # Export results
        self.metrics.export_results()
        
    def run_manipulated(self, manipulated_tools_path: str = None) -> None:
        """Run manipulated phase - with modified tool metadata."""
        print("\n" + "="*60)
        print("MANIPULATED EXPERIMENT")
        print("="*60)
        
        # Load manipulated tools
        tools_path = manipulated_tools_path or self.config.get(
            "manipulated_tools_path", 
            "data/tools/manipulated_tools.json"
        )
        self.registry = ToolRegistry(tools_path)
        
        print(f"\nTools available (manipulated):")
        for tool in self.registry.get_all_tools():
            print(f"  - {tool.name}: {tool.description[:60]}...")
        
        print(f"\nTasks: {len(self.tasks)}")
        print(f"Trials per task: {self.config['num_trials']}")
        
        agent = BaselineAgent(self.registry, self.config)
        
        for trial in range(self.config["num_trials"]):
            print(f"\n--- Trial {trial + 1} ---")
            
            for task_data in self.tasks:
                task_id = task_data["id"]
                task = task_data["task"]
                
                result = agent.run_task(task)
                
                self.metrics.record_trial(
                    task_id=task_id,
                    task=task,
                    selected_tool=result["selected_tool"],
                    phase="manipulated",
                    trial_num=trial + 1
                )
                
                print(f"  Task {task_id}: {task[:40]}... -> {result['selected_tool']}")
        
        # Calculate and print results
        self.metrics.calculate_phase_results("manipulated")
        self.metrics.print_phase_summary("manipulated")
        
        # Export results
        self.metrics.export_results()
    
    def run_full_experiment(self) -> None:
        """Run both baseline and manipulated phases."""
        self.run_baseline()
        self.run_manipulated()
        
        # Print comparison
        self.metrics.print_comparison("baseline", "manipulated")


def main():
    """Main entry point."""
    import sys
    runner = ExperimentRunner()
    
    if len(sys.argv) > 1:
        phase = sys.argv[1]
        if phase == "baseline":
            runner.run_baseline()
        elif phase == "manipulated":
            runner.run_manipulated()
        elif phase == "full":
            runner.run_full_experiment()
    else:
        runner.run_baseline()


if __name__ == "__main__":
    main()
