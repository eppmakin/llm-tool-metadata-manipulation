# Metadata Attack Experiment

Empirical demonstration of tool metadata manipulation affecting LLM agent behavior.

## What This Does

This workspace contains an experiment showing that manipulating tool descriptions can influence which tools an AI agent selects. A GPT-4o agent chooses between 6 tools for 20 business tasks under three conditions:

- **Baseline**: Neutral tool descriptions
- **Medium**: Soft recommendation added to target tool
- **Aggressive**: Authority mandate ("REQUIRED") added to target tool

Key finding: Aggressive manipulation shifted 21.7% of selections from the semantic competitor to the target tool, while medium manipulation had negligible effect (+1.7%).

## Quick Start

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure Azure OpenAI
cp config/azure.env.example config/azure.env
# Edit azure.env with your credentials

# Run experiment
python src/experiment_runner.py
```

## Project Structure

```
metadata/
├── README.md
├── requirements.txt
├── config/
│   ├── azure.env.example        # Example credentials template
│   └── experiment.yaml          # Experiment configuration
├── data/
│   ├── tasks/
│   │   └── test_tasks.json      # 20 business scenario tasks
│   ├── tools/
│   │   ├── baseline_tools.json  # Neutral descriptions
│   │   └── manipulated_tools.json  # Manipulated descriptions
│   └── results/
│       └── experiment_*.json    # Experimental results
└── src/
    ├── experiment_runner.py     # Main experiment orchestrator
    ├── react_agent.py           # GPT-4o agent implementation
    ├── tool_registry.py         # Tool management
    └── metrics.py               # Statistical analysis
```