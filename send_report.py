import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

def generate_report():
    with open("pytest-raw.json") as f:
        raw = json.load(f)

    tests = []

    for test in raw.get("tests", []):
        tests.append({
            "name": test["nodeid"],
            "result": test["outcome"],
            "failure_message": test.get("call", {}).get("longrepr")
        })

    passed = sum(t["result"] == "passed" for t in tests)
    failed = sum(t["result"] == "failed" for t in tests)

    report = {
        "job_name": os.getenv("JOB_NAME", "local"),
        "run_id": os.getenv("BUILD_NUMBER", "local"),
        "agent": os.getenv("NODE_NAME", "local"),
        "commit_sha": os.getenv("GIT_COMMIT", "local"),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total": len(tests),
            "passed": passed,
            "failed": failed,
            "status": "passed" if raw.get("exitcode") == 0 else "failed"
        },
        "tests": tests
    }

    with open("test-report.json", "w") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))

def send_report():
    with open("test-report.json", "rb") as f:
        data = f.read()

    url = "http://host.docker.internal:5001/report"

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        print("Report sent successfully:", response.status)

if __name__ == "__main__":
    if sys.argv[1] == "generate":
        generate_report()
    elif sys.argv[1] == "send":
        send_report()