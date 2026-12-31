# Self-Healing Server System

## Project Overview
The Self-Healing Server System is designed to automatically detect service failures and recover them without manual intervention.

## Features
- Automatic service monitoring
- Health check mechanism
- Failure detection
- Automatic service restart
- Retry mechanism
- Incident logging
- Docker containerization
- Jenkins CI/CD pipeline

## Technologies Used
- Python
- Flask
- HTML
- CSS
- Docker
- Jenkins
- Git and GitHub
- Pytest

## Project Structure
- `app.py` – Web application
- `service.py` – Service management
- `healer.py` – Failure detection and recovery
- `test_healer.py` – Automated tests
- `Dockerfile` – Docker image configuration
- `Jenkinsfile` – CI/CD pipeline
- `docker-compose.yml` – Container orchestration
- `requirements.txt` – Python dependencies

## How to Run

1. Clone the repository.
2. Install dependencies using `pip install -r requirements.txt`.
3. Run the application using `python app.py`.
4. Open `http://localhost:5000` in your browser.

## CI/CD Pipeline
Jenkins automates the following stages:
1. Checkout source code.
2. Install dependencies.
3. Run automated tests.
4. Build Docker image.

## Testing
The project includes five automated test cases using Pytest.

All five tests passed successfully.
Jenkins automatic build testing.
Automatic Jenkins polling verification - Test 2.

## Author
Manya R
Prarthana S
Prarthana D
