
# OreVision Project Overview

OreVision is a real-time knowledge mining project built with a Spring Boot backend and a Python FastAPI AI service.

The Spring Boot API exposes dashboard summary, knowledge, anomaly, and chatbot endpoints. The FastAPI service loads mining data from CSV and provides numerical summaries and statistical anomaly detection.

The AI assistant uses retrieval-augmented generation to retrieve relevant project documents and combine that evidence with mining dataset statistics when answering user questions.

The presence of a CSV file does not itself establish that telemetry is streaming in real time. Live streaming requires a separately configured sensor or event pipeline.
