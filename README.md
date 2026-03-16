# CI/CD Pipeline Automation Tool

A Python-based DevOps CI/CD pipeline simulator that automates Build, Test, and Deploy stages with automated status reporting, traceability logging, and deployment history tracking.

## Features

- **Build Stage** — Runs configurable build steps (dependency install, compile, lint, artifact generation)
- **Test Stage** — Executes unit, integration, boundary, and regression test cases with pass/fail tracking
- **Deploy Stage** — Deploys to configurable environments (staging/production); skipped if prior stages fail
- **Automated Reports** — Generates JSON report + human-readable summary per run
- **Traceability Log** — Maintains bi-directional traceability between pipeline config and deployment history
- **Deployment History** — Appends every run to a persistent deployment log

## Project Structure

```
cicd-pipeline-tool/
├── pipeline.py          # Main pipeline engine
├── pipeline.yaml        # Sample pipeline configuration
├── requirements.txt     # Dependencies
├── logs/                # Deployment history logs (auto-created)
│   └── deployment_history.log
└── reports/             # Per-run JSON reports + summaries (auto-created)
    ├── report_<run_id>.json
    └── summary_<run_id>.txt
```
