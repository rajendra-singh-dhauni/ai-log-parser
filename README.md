# ErroLogDemo

Simple CrewAI workflow that analyzes log files, investigates likely causes, and generates remediation guidance.

## What this project does

- Reads a log file using a file-read tool
- Analyzes errors and failure patterns
- Searches for related solutions and documentation
- Produces a final remediation plan

Outputs are written to `task_outputs/`:

- `log_analysis.md`
- `investigation_report.md`
- `solution_plan.md`

## Project structure

- `main.py` - entry point that runs the crew
- `agents.py` - agent and LLM configuration
- `tasks.py` - task definitions and output files
- `tools.py` - tool setup (file reader and Exa search)
- `dummy_logs/` - sample logs

## Requirements

- Python 3.10+
- OpenRouter API key
- Exa API key

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env` in the project root:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
EXA_API_KEY=your_exa_api_key
```

## Run

```bash
python main.py
```

## Run Web App

```bash
streamlit run web_app.py
```

In the web UI, you can:

- paste error logs directly, or
- upload a `.log` / `.txt` file

Then click **Analyze and Suggest Fix** to generate:

- `task_outputs/log_analysis.md`
- `task_outputs/investigation_report.md`
- `task_outputs/solution_plan.md`

## Notes

- Keep log paths inside the project workspace (for example `dummy_logs/...`).
- Do not commit `.env` or any real API keys.
