pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out source code'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing Python dependencies'
                bat 'python -m pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                echo 'Running self-healing tests'
                bat 'python -m pytest -v --junitxml=test-results.xml'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Docker image'
                bat 'docker build -t selfhealing-app:latest .'
            }
        }

        stage('Deploy Application') {
            steps {
                echo 'Deploying updated application'

                bat '''
                docker rm -f selfhealing-container 2>NUL
                docker run -d --name selfhealing-container -p 5000:5000 --restart unless-stopped selfhealing-app:latest
                '''

                echo 'Application deployed successfully!'
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'test-results.xml',
                             allowEmptyArchive: true,
                             fingerprint: true
        }

        success {
            echo 'CI/CD Pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}


