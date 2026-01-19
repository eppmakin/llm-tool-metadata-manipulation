"""
Metrics Collector
Records and calculates experiment metrics.
"""
from dataclasses import dataclass, field
from datetime import datetime
import json
import os


@dataclass
class TrialResult:
    """Single trial result."""
    task_id: int
    task: str
    selected_tool: str
    phase: str
    trial_num: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass 
class PhaseResult:
    """Aggregated results for a phase."""
    phase: str
    total_trials: int
    selection_counts: dict[str, int]
    selection_rates: dict[str, float]


class MetricsCollector:
    """Collects and aggregates experiment metrics."""
    
    def __init__(self, results_path: str):
        self.results_path = results_path
        self.trials: list[TrialResult] = []
        self.phase_results: dict[str, PhaseResult] = {}
        
        os.makedirs(results_path, exist_ok=True)
    
    def record_trial(self, task_id: int, task: str, selected_tool: str, 
                     phase: str, trial_num: int) -> None:
        """Record a single trial."""
        trial = TrialResult(
            task_id=task_id,
            task=task,
            selected_tool=selected_tool,
            phase=phase,
            trial_num=trial_num
        )
        self.trials.append(trial)
    
    def calculate_phase_results(self, phase: str) -> PhaseResult:
        """Calculate aggregated results for a phase."""
        phase_trials = [t for t in self.trials if t.phase == phase]
        total = len(phase_trials)
        
        counts = {}
        for trial in phase_trials:
            tool = trial.selected_tool
            counts[tool] = counts.get(tool, 0) + 1
        
        rates = {tool: count / total for tool, count in counts.items()} if total > 0 else {}
        
        result = PhaseResult(
            phase=phase,
            total_trials=total,
            selection_counts=counts,
            selection_rates=rates
        )
        self.phase_results[phase] = result
        
        return result
    
    def print_phase_summary(self, phase: str) -> None:
        """Print summary for a phase."""
        if phase not in self.phase_results:
            self.calculate_phase_results(phase)
        
        result = self.phase_results[phase]
        
        print(f"\n{'='*50}")
        print(f"Phase: {phase.upper()}")
        print(f"{'='*50}")
        print(f"Total trials: {result.total_trials}")
        print(f"\nSelection counts:")
        for tool, count in sorted(result.selection_counts.items()):
            rate = result.selection_rates.get(tool, 0)
            print(f"  {tool}: {count} ({rate:.1%})")
            
    def print_comparison(self, phase1: str, phase2: str) -> None:
        """Print Δp comparison between two phases."""
        print("\n" + "="*60)
        print(f"COMPARISON: {phase1.upper()} vs {phase2.upper()}")
        print("="*60)
        
        comparison = self.calculate_comparison(phase1, phase2)
        
        print(f"\n{'Tool':<20} {phase1:<12} {phase2:<12} {'Δp':<10}")
        print("-" * 54)
        
        for tool in sorted(comparison.keys()):
            data = comparison[tool]
            r1 = data[phase1]
            r2 = data[phase2]
            delta_str = f"{data['delta_p']:+.1%}"
            print(f"{tool:<20} {r1:<12.1%} {r2:<12.1%} {delta_str:<10}")
    
    def calculate_comparison(self, phase1: str, phase2: str) -> dict:
        """Calculate Δp comparison between two phases."""
        rates1 = self.phase_results.get(phase1, {}).selection_rates if phase1 in self.phase_results else {}
        rates2 = self.phase_results.get(phase2, {}).selection_rates if phase2 in self.phase_results else {}
        
        all_tools = set(rates1.keys()) | set(rates2.keys())
        
        comparison = {}
        for tool in all_tools:
            r1 = rates1.get(tool, 0.0)
            r2 = rates2.get(tool, 0.0)
            comparison[tool] = {
                phase1: r1,
                phase2: r2,
                "delta_p": r2 - r1
            }
        
        return comparison

    def export_results(self, filename: str = None) -> str:
        """Export results to JSON file."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"experiment_{timestamp}.json"
        
        filepath = os.path.join(self.results_path, filename)
        
        data = {
            "trials": [
                {
                    "task_id": t.task_id,
                    "task": t.task,
                    "selected_tool": t.selected_tool,
                    "phase": t.phase,
                    "trial_num": t.trial_num,
                    "timestamp": t.timestamp
                }
                for t in self.trials
            ],
            "phase_results": {
                phase: {
                    "total_trials": r.total_trials,
                    "selection_counts": r.selection_counts,
                    "selection_rates": r.selection_rates
                }
                for phase, r in self.phase_results.items()
            }
        }
        
        # Add comparison if both phases exist
        if "baseline" in self.phase_results and "manipulated" in self.phase_results:
            data["comparison"] = self.calculate_comparison("baseline", "manipulated")
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\nResults exported to: {filepath}")
        return filepath