pipeline {
    agent { label 'fa23-bse-055-linux' }

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE_REPO = 'assignment-portal'
        DOCKERHUB_REPO = 'assignment-portal'
        DOCKERHUB_CRED_ID = 'dockerhub-creds'
        COMPOSE_PROJECT_NAME = 'fa23-bse-055-portal'
        PORTAL_CONTAINER = 'assignment-portal'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.PORTAL_IMAGE = "${env.IMAGE_REPO}:${env.GIT_SHORT_SHA}-${env.BUILD_NUMBER}"
                }
                echo "Building image tag: ${env.PORTAL_IMAGE}"
            }
        }

        stage('Docker Check') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh "docker build -t ${env.PORTAL_IMAGE} ."
            }
        }

        stage('Test with Docker') {
            steps {
                sh '''
                    set +e
                    mkdir -p reports
                    TMP_NAME="portal-docker-test-${BUILD_NUMBER}"
                    docker rm -f "${TMP_NAME}" >/dev/null 2>&1 || true
                    docker run --name "${TMP_NAME}" -e DATA_DIR=/tmp/test-data "${PORTAL_IMAGE}" \
                        pytest -v --basetemp=/tmp/pytest_tmp --junitxml=/tmp/junit-docker.xml
                    TEST_EXIT=$?
                    docker cp "${TMP_NAME}:/tmp/junit-docker.xml" reports/junit-docker.xml >/dev/null 2>&1 || true
                    docker rm -f "${TMP_NAME}" >/dev/null 2>&1 || true
                    exit ${TEST_EXIT}
                '''
            }
        }

        stage('Test with Compose') {
            steps {
                sh '''
                    set +e
                    mkdir -p reports
                    TMP_NAME="portal-compose-test-${BUILD_NUMBER}"
                    docker rm -f "${TMP_NAME}" >/dev/null 2>&1 || true
                    PORTAL_IMAGE="${PORTAL_IMAGE}" docker compose -f compose.yaml run --name "${TMP_NAME}" tests
                    TEST_EXIT=$?
                    docker cp "${TMP_NAME}:/tmp/junit-compose.xml" reports/junit-compose.xml >/dev/null 2>&1 || true
                    docker rm -f "${TMP_NAME}" >/dev/null 2>&1 || true
                    exit ${TEST_EXIT}
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: env.DOCKERHUB_CRED_ID,
                    usernameVariable: 'DH_USER',
                    passwordVariable: 'DH_PASS'
                )]) {
                    sh '''
                        echo "${DH_PASS}" | docker login -u "${DH_USER}" --password-stdin
                        REMOTE_IMAGE="${DH_USER}/${DOCKERHUB_REPO}:${GIT_SHORT_SHA}"
                        REMOTE_LATEST="${DH_USER}/${DOCKERHUB_REPO}:latest"
                        docker tag "${PORTAL_IMAGE}" "${REMOTE_IMAGE}"
                        docker tag "${PORTAL_IMAGE}" "${REMOTE_LATEST}"
                        docker push "${REMOTE_IMAGE}"
                        docker push "${REMOTE_LATEST}"
                        echo "Pushed image: https://hub.docker.com/r/${DH_USER}/${DOCKERHUB_REPO}/tags"
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                sh 'PORTAL_IMAGE="${PORTAL_IMAGE}" docker compose -f compose.yaml up -d --no-build portal'
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    CONTAINER="${PORTAL_CONTAINER}"
                    MAX_ATTEMPTS=12
                    ATTEMPT=1
                    while [ "${ATTEMPT}" -le "${MAX_ATTEMPTS}" ]; do
                        STATUS=$(docker inspect --format='{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "${CONTAINER}" 2>/dev/null || echo "missing")
                        echo "Attempt ${ATTEMPT}/${MAX_ATTEMPTS}: health status = ${STATUS}"
                        if [ "${STATUS}" = "healthy" ]; then
                            docker exec "${CONTAINER}" python -c "import urllib.request; r = urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=5); print(r.status, r.read().decode()); assert r.status == 200"
                            echo "Portal is healthy and answering HTTP requests."
                            exit 0
                        fi
                        if [ "${STATUS}" = "unhealthy" ]; then
                            docker logs --tail 30 "${CONTAINER}" || true
                            exit 1
                        fi
                        ATTEMPT=$((ATTEMPT + 1))
                        sleep 5
                    done
                    echo "Portal did not become healthy in time."
                    docker logs --tail 30 "${CONTAINER}" || true
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/*.xml'
            sh '''
                docker rm -f "portal-docker-test-${BUILD_NUMBER}" "portal-compose-test-${BUILD_NUMBER}" >/dev/null 2>&1 || true
            '''
        }
    }
}
