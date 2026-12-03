# OreVision — Real-Time Knowledge Mining System

**An AI-powered mining intelligence platform for data analysis, anomaly detection, knowledge discovery, and intelligent user interaction.**

OreVision is a web-based knowledge mining prototype designed to analyze mining-related data, identify unusual patterns, and present useful insights through an interactive dashboard and AI-powered conversational interface.

The project integrates a **Spring Boot backend**, a **Python FastAPI AI service**, and a **MySQL database**, with a browser-based dashboard and authentication interface.

---

## 📌 Project Overview

Mining operations involve several important parameters, including temperature, humidity, methane levels, vibration, pressure, depth, and production rate.

OreVision brings these parameters together in a centralized platform where users can explore mining data, view summary statistics, identify statistical anomalies, and interact with an AI assistant.

The current prototype uses a historical mining dataset containing **501 records**. Live sensor integration is a planned extension and has not yet been demonstrated.

---

## 📸 Application Screenshots

### 1. Face Authentication
![OreVision Face Authentication](docs/screenshots/orevision-face-login.png)

### 2. Password Login
![OreVision Password Login](docs/screenshots/orevision-password-login.png)

### 3. Mining Analytics Dashboard
![OreVision Dashboard](docs/screenshots/orevision-dashboard.png)

### 4. Anomaly Detection Results
![OreVision Anomaly Detection](docs/screenshots/orevision-anomaly-results.png)


## 🎯 Objectives

- Develop a centralized platform for mining data analysis.
- Load, validate, and preprocess mining-related datasets.
- Apply analytical techniques to identify unusual data patterns.
- Present mining statistics through an interactive dashboard.
- Provide a conversational interface for mining-related queries.
- Implement user registration and password-based authentication.
- Prototype face-based authentication with password fallback.
- Store application and user information using MySQL.
- Establish a modular architecture that can support future live sensor integration.

---

## 🚀 Key Features

### 1. Mining Data Processing

- Loading and validation of mining datasets.
- Processing of temperature, humidity, methane, vibration, pressure, depth, and production-rate parameters.
- Historical data analysis.
- Support for future integration with live sensor sources.

### 2. AI and Anomaly Detection

- Statistical anomaly identification using the Interquartile Range (IQR) method.
- Identification of unusual mining parameter values.
- Presentation of potential anomalies with parameter values and detection reasons.
- Python-based analytics service using FastAPI.

*Note: Anomaly flags are statistical indicators and are not confirmed equipment failures or safety incidents.*

### 3. Interactive Dashboard

- Total dataset record count.
- Average temperature, methane, and vibration metrics.
- Mining telemetry statistics.
- Anomaly overview and detected mining alerts.
- Data refresh and analysis controls.
- Historical mining data visualization.

### 4. User Authentication

- User registration and login.
- Password hashing using BCrypt.
- Face detection using OpenCV YuNet.
- Face feature extraction and comparison using OpenCV SFace.
- Encrypted face-template storage.
- Face-first login interface with password fallback.

*Note: Face authentication is a prototype. Liveness detection and production-grade session security require further development.*

### 5. AI-Powered Chatbot

- Conversational interface for mining-related queries.
- Integration with the Python AI service.
- Responses based on available project data and knowledge-processing functionality.
- Future scope for Retrieval-Augmented Generation (RAG).

### 6. Knowledge and Analytics

- Mining data summary and analysis.
- Knowledge-processing API integration.
- Historical parameter exploration.
- Statistical identification of unusual records.

---

## 🖥️ Application Screenshots

### Face Authentication Login

![OreVision Face Authentication](docs/screenshots/orevision-face-login.jpg)

### Password Login Fallback

![OreVision Password Login](docs/screenshots/orevision-password-login.jpg)

### Mining Analytics Dashboard

![OreVision Dashboard](docs/screenshots/orevision-dashboard.jpg)

### Anomaly Detection Results

![OreVision Anomaly Detection](docs/screenshots/orevision-anomaly-results.jpg)

---

## 🏗️ System Architecture

```text
        Historical Mining Dataset
                  |
                  v
          Data Ingestion
                  |
                  v
       Data Validation and Processing
                  |
                  v
          Python FastAPI Service
                  |
          +-------+--------+
          |                |
          v                v
    Data Analytics    Anomaly Detection
          |                |
          +-------+--------+
                  |
                  v
          Spring Boot Backend
                  |
          +-------+--------+
          |                |
          v                v
      MySQL Database    REST APIs
                           |
                           v
                   Web Application
                           |
                 +---------+---------+
                 |                   |
                 v                   v
             Dashboard           AI Chatbot

       User Authentication
       Face + Password Login
```

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Java 17, Spring Boot |
| AI Service | Python, FastAPI |
| Database | MySQL |
| Data Analysis | Python, Pandas |
| Anomaly Detection | IQR statistical method |
| Face Detection | OpenCV YuNet |
| Face Recognition | OpenCV SFace |
| Password Security | BCrypt |
| Face Template Security | AES-GCM encryption |
| Version Control | Git and GitHub |

---

## 📂 Project Structure

```text
Real-Time-Knowledge-Mining/
│
├── ai-service/
│   ├── data/
│   ├── models/
│   ├── knowledge_base/
│   ├── main.py
│   ├── face_api.py
│   ├── face_auth.py
│   ├── ingestion.py
│   └── requirements.txt
│
├── backend/
│   ├── src/
│   │   └── main/
│   │       ├── java/
│   │       └── resources/
│   ├── pom.xml
│   └── mvnw
│
├── database/
│
├── docs/
│   └── screenshots/
│       ├── orevision-face-login.jpg
│       ├── orevision-password-login.jpg
│       ├── orevision-dashboard.jpg
│       └── orevision-anomaly-results.jpg
│
├── frontend/
│
├── .gitignore
└── README.md
```

---

## ⚙️ Running the Project Locally

### Prerequisites

- Java 17
- Python 3
- MySQL
- Maven (or the included Maven wrapper)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/RoshanR-tech/Real-Time-Knowledge-Mining-System.git
cd Real-Time-Knowledge-Mining-System
```

### 2. Configure environment variables

Configure your database password and face encryption key locally. Do not commit secrets to GitHub.

```bash
export DB_PASSWORD='your_mysql_password'
export FACE_ENCRYPTION_KEY='your_base64_32_byte_key'
```

Create the `knowledge_mining` MySQL database and ensure the application database configuration matches your local setup.

### 3. Start the AI service

```bash
cd ai-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

FastAPI documentation:

`http://127.0.0.1:8001/docs`

### 4. Start the Spring Boot backend

Open another terminal:

```bash
cd backend
./mvnw spring-boot:run
```

Application login page:

`http://localhost:8080/login.html`

Dashboard:

`http://localhost:8080/index.html`

---

## 🧪 Current Implementation Status

| Module | Status |
|---|---|
| Spring Boot backend foundation | Implemented |
| MySQL connectivity | Implemented |
| Mining dataset loading | Implemented |
| Dashboard and summary metrics | Implemented |
| Statistical anomaly detection | Implemented |
| FastAPI integration | Implemented |
| AI chatbot interface | Prototype implemented |
| User registration and password login | Implemented |
| Face detection and embedding extraction | Prototype implemented |
| Face enrollment and verification | Prototype implemented |
| End-to-end face login validation | Further testing required |
| Live IoT sensor integration | Future scope |
| Production-grade authentication and liveness detection | Future scope |

---

## 🔮 Future Enhancements

- Integration with live mining sensors and IoT devices.
- Real-time streaming data ingestion.
- Predictive maintenance using trained machine learning models.
- Improved anomaly detection with domain-validated datasets.
- Real-time alerts and notifications.
- Retrieval-Augmented Generation (RAG) for improved knowledge retrieval.
- Face liveness detection and stronger authentication security.
- Cloud deployment and scalable infrastructure.
- Comprehensive model evaluation and performance benchmarking.

---

## 👨‍💻 Project Team

**Project:** Real-Time Knowledge Mining System — OreVision  
**Project ID:** PRJ_125  
**Course:** CSE7102 — Mini Project

| Student Name | USN |
|---|---|
| Roshan.R | 20231ISE0003 |
| Sam Santhosh | 20231ISE0011 |
| Tejal Pavan | 20231ISE0006 |

**Program Project Coordinator:** Ms. Sumita Guddin  
**Head of Department:** Dr. Gopal K Shyam

---

## 📚 References

1. F. T. Liu, K. M. Ting, and Z.-H. Zhou, “Isolation Forest,” *Proceedings of the 8th IEEE International Conference on Data Mining*, 2008.
2. OpenCV Documentation: https://docs.opencv.org/
3. FastAPI Documentation: https://fastapi.tiangolo.com/
4. Spring Boot Documentation: https://docs.spring.io/spring-boot/
5. MySQL Documentation: https://dev.mysql.com/doc/
6. OpenCV Zoo: https://github.com/opencv/opencv_zoo

---

## 📌 Project Repository

**GitHub:** https://github.com/RoshanR-tech/Real-Time-Knowledge-Mining-System

*OreVision — Mining Data. Intelligent Insights.*
