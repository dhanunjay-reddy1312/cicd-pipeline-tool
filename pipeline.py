"""
CI/CD Pipeline Automation Tool
Author: Vemulapati Dhanunjaya Reddy
Description: Simulates a CI/CD pipeline with Build, Test, and Deploy stages.
             Generates automated status reports and maintains deployment logs.
"""

import yaml
import json
import os
import sys
import time
import random
import datetime

LOGS_DIR = "logs"
REPORTS_DIR = "reports"

def ensure_dirs():
    os.makedirs(LOGS_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

def log(message, level="INFO"):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}"
    print(line)
    return line

def load_config(config_path):
    with open(config_path, "r") as f:
        return yaml.safe_load(f)

def run_build_stage(config):
    log("=" * 50)
    log("STAGE: BUILD")
    log("=" * 50)
    results = {"stage": "build", "steps": [], "status": "success"}

    for step in config.get("build", {}).get("steps", []):
        log(f"Running: {step['name']}")
        time.sleep(0.3)
        # Simulate occasional failure based on config
        fail_rate = step.get("fail_rate", 0)
        passed = random.random() > fail_rate
        status = "PASSED" if passed else "FAILED"
        log(f"  {step['name']} -> {status}", level="INFO" if passed else "ERROR")
        results["steps"].append({"name": step["name"], "status": status})
        if not passed:
            results["status"] = "failed"
            log(f"Build failed at step: {step['name']}", level="ERROR")
            return results

    log("BUILD STAGE: SUCCESS")
    return results

def run_test_stage(config):
    log("=" * 50)
    log("STAGE: TEST")
    log("=" * 50)
    results = {"stage": "test", "steps": [], "status": "success",
               "passed": 0, "failed": 0, "total": 0}

    for test in config.get("test", {}).get("cases", []):
        log(f"Running test: {test['name']}")
        time.sleep(0.2)
        fail_rate = test.get("fail_rate", 0)
        passed = random.random() > fail_rate
        status = "PASSED" if passed else "FAILED"
        log(f"  [{status}] {test['name']} — {test.get('description', '')}")
        results["steps"].append({"name": test["name"], "status": status,
                                  "description": test.get("description", "")})
        results["total"] += 1
        if passed:
            results["passed"] += 1
        else:
            results["failed"] += 1

    if results["failed"] > 0:
        results["status"] = "failed"
        log(f"TEST STAGE: {results['passed']}/{results['total']} passed — FAILED", level="ERROR")
    else:
        log(f"TEST STAGE: {results['passed']}/{results['total']} passed — SUCCESS")

    return results

def run_deploy_stage(config, build_ok, test_ok):
    log("=" * 50)
    log("STAGE: DEPLOY")
    log("=" * 50)
    results = {"stage": "deploy", "steps": [], "status": "skipped"}

    if not build_ok or not test_ok:
        log("Deploy SKIPPED — previous stage failed.", level="WARN")
        return results

    env = config.get("deploy", {}).get("environment", "staging")
    log(f"Target environment: {env}")

    for step in config.get("deploy", {}).get("steps", []):
        log(f"Deploying: {step['name']}")
        time.sleep(0.4)
        fail_rate = step.get("fail_rate", 0)
        passed = random.random() > fail_rate
        status = "PASSED" if passed else "FAILED"
        log(f"  {step['name']} -> {status}", level="INFO" if passed else "ERROR")
        results["steps"].append({"name": step["name"], "status": status})
        if not passed:
            results["status"] = "failed"
            return results

    results["status"] = "success"
    log("DEPLOY STAGE: SUCCESS")
    return results

def generate_report(run_id, config, stages, start_time, end_time):
    duration = round((end_time - start_time).total_seconds(), 2)
    overall = "SUCCESS" if all(s["status"] == "success" for s in stages) else "FAILED"

    report = {
        "run_id": run_id,
        "pipeline": config.get("pipeline_name", "Unnamed Pipeline"),
        "timestamp": start_time.strftime("%Y-%m-%d %H:%M:%S"),
        "duration_seconds": duration,
        "overall_status": overall,
        "stages": stages,
        "traceability": {
            "config_file": "pipeline.yaml",
            "run_id": run_id,
            "triggered_by": "manual",
            "environment": config.get("deploy", {}).get("environment", "staging")
        }
    }

    report_path = os.path.join(REPORTS_DIR, f"report_{run_id}.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    # Human-readable summary
    summary_path = os.path.join(REPORTS_DIR, f"summary_{run_id}.txt")
    with open(summary_path, "w") as f:
        f.write(f"CI/CD PIPELINE REPORT\n")
        f.write(f"{'=' * 50}\n")
        f.write(f"Pipeline : {report['pipeline']}\n")
        f.write(f"Run ID   : {run_id}\n")
        f.write(f"Timestamp: {report['timestamp']}\n")
        f.write(f"Duration : {duration}s\n")
        f.write(f"Status   : {overall}\n")
        f.write(f"\nSTAGE RESULTS\n{'=' * 50}\n")
        for stage in stages:
            f.write(f"\n[{stage['status'].upper()}] {stage['stage'].upper()}\n")
            for step in stage.get("steps", []):
                icon = "✓" if step["status"] == "PASSED" else "✗"
                f.write(f"  {icon} {step['name']}\n")
        f.write(f"\nTRACEABILITY\n{'=' * 50}\n")
        for k, v in report["traceability"].items():
            f.write(f"  {k}: {v}\n")

    log(f"\nReport saved: {report_path}")
    log(f"Summary saved: {summary_path}")
    return report

def write_deployment_log(run_id, report):
    log_path = os.path.join(LOGS_DIR, "deployment_history.log")
    with open(log_path, "a") as f:
        f.write(f"{report['timestamp']} | {run_id} | {report['pipeline']} | "
                f"{report['overall_status']} | {report['duration_seconds']}s\n")

def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else "pipeline.yaml"

    if not os.path.exists(config_path):
        print(f"Error: Config file '{config_path}' not found.")
        sys.exit(1)

    ensure_dirs()
    config = load_config(config_path)
    run_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    start_time = datetime.datetime.now()

    log(f"Pipeline: {config.get('pipeline_name', 'Unnamed')}")
    log(f"Run ID  : {run_id}")
    log(f"Started : {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    log("")

    build = run_build_stage(config)
    test  = run_test_stage(config)
    deploy = run_deploy_stage(config, build["status"] == "success", test["status"] == "success")

    end_time = datetime.datetime.now()
    stages = [build, test, deploy]
    report = generate_report(run_id, config, stages, start_time, end_time)
    write_deployment_log(run_id, report)

    log(f"\nOVERALL STATUS: {report['overall_status']}")
    sys.exit(0 if report["overall_status"] == "SUCCESS" else 1)

if __name__ == "__main__":
    main()
