pipeline {
    agent { label 'fa23-bse-055-linux' }

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job: ${env.JOB_NAME}"
                echo "Build: ${env.BUILD_NUMBER}"
                echo "Agent: ${env.NODE_NAME}"
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'python3 -m venv .ci-venv'
                sh '.ci-venv/bin/python -m pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                sh 'rm -f pytest-raw.json test-report.json'
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '.ci-venv/bin/python -m pytest -v --json-report --json-report-file=pytest-raw.json'
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '.ci-venv/bin/python send_report.py generate'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'pytest-raw.json,test-report.json',
                                 fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '.ci-venv/bin/python send_report.py send'
            }
        }
    }
}