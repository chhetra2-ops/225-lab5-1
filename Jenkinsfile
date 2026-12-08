
pipeline {
    agent any

    environment {
        DOCKER_CREDENTIALS_ID = 'abishek20051-dockerhub'
        DOCKER_IMAGE = 'abishek20051/225-lab5-1'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
        GITHUB_URL = 'https://github.com/chhetra2-ops/225-lab5-1.git'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout([$class: 'GitSCM',
                    branches: [[name: '*/main']],
                    userRemoteConfigs: [[url: "${GITHUB_URL}"]]
                ])
            }
        }

        stage('Static Code Testing') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app \
                    python:3.9-slim \
                    sh -c "pip install --no-cache-dir -r requirements-dev.txt && flake8 main.py test_app.py"
                '''
            }
        }

        stage('Run Python Tests') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app \
                    python:3.9-slim \
                    sh -c "pip install --no-cache-dir -r requirements-dev.txt && pytest -v"
                '''
            }
        }

        stage('Security Scan') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app \
                    python:3.9-slim \
                    sh -c "pip install --no-cache-dir pip-audit && pip-audit -r requirements.txt"
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    docker.withRegistry('https://registry.hub.docker.com', "${DOCKER_CREDENTIALS_ID}") {
                        docker.build("${DOCKER_IMAGE}:${IMAGE_TAG}")
                    }
                }
            }
        }

        stage('Push Docker Image') {
            steps {
                script {
                    docker.withRegistry('https://index.docker.io/v1/', "${DOCKER_CREDENTIALS_ID}") {
                        docker.image("${DOCKER_IMAGE}:${IMAGE_TAG}").push()
                    }
                }
            }
        }

        stage('Deploy to Dev Environment') {
            steps {
                withKubeConfig([credentialsId: 'chhetra2-225']) {
                    sh "sed -i 's|${DOCKER_IMAGE}:latest|${DOCKER_IMAGE}:${IMAGE_TAG}|' deployment-dev.yaml"
                    sh "kubectl apply -f deployment-dev.yaml"
                }
            }
        }

        stage('Check Kubernetes Cluster') {
            steps {
                withKubeConfig([credentialsId: 'chhetra2-225']) {
                    sh "kubectl get deployment lab5-flask-deployment"
                    sh "kubectl get pods -l app=lab5-flask"
                    sh "kubectl get service lab5-flask-service"
                }
            }
        }
    }

    post {
        success {
            slackSend color: "good", message: "Lab 5.1 Build Completed: ${env.JOB_NAME} ${env.BUILD_NUMBER}"
        }
        unstable {
            slackSend color: "warning", message: "Lab 5.1 Build Unstable: ${env.JOB_NAME} ${env.BUILD_NUMBER}"
        }
        failure {
            slackSend color: "danger", message: "Lab 5.1 Build Failed: ${env.JOB_NAME} ${env.BUILD_NUMBER}"
        }
    }
}
