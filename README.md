# Assignment Submission Portal – Jenkins CI

**Student:** Obaid Ur Rehman  
**Registration Number:** FA23-BSE-055  
**Course:** CSC418 – DevOps for Cloud Computing

## Project Overview

This project is a Flask-based Assignment Submission Portal that validates student information and submission URLs. Jenkins automates the testing process whenever changes are pushed to GitHub.

## Local Setup

1. Create a Python virtual environment: `python -m venv .venv`
2. Install dependencies: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
3. Run the application: `.\.venv\Scripts\python.exe app.py`
4. Open http://localhost:5000.

## Automated Testing

Run `.\.venv\Scripts\python.exe -m pytest -v`.

The tests cover valid submissions, missing registration numbers and invalid URLs.

## Jenkins Setup

1. Start Docker Desktop.
2. Run `docker compose up -d controller`.
3. Open http://localhost:8081.
4. Set the Controller executors to zero.
5. Create a permanent Agent named `fa23-bse-055-linux` with one executor and the same label.
6. Set the Agent workspace to `/home/jenkins/agent`.
7. Set the JENKINS_SECRET environment variable using the Agent connection secret.
8. Start the Agent using `docker compose --profile agent up -d --build agent`.

## Report Receiver

Run `.\.venv\Scripts\python.exe receiver.py` on the host computer before starting the pipeline.

The receiver listens on port 5001 and stores test results in test-report.json.

## Pipeline Stages

1. Checkout
2. Environment Check
3. Install Dependencies
4. Test
5. Generate Report
6. Archive Artifacts
7. Send Report

The pipeline uses SCM polling to detect GitHub changes. Failed tests mark the build as failed while allowing report generation, archiving and delivery to continue.