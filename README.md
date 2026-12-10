# ForeSight-Aero

**See the airflow before you build.**

Foresight Aero is an AI-powered virtual wind tunnel for car design. Adjust a car's shape with sliders and a TensorFlow model trained on thousands of CFD simulations (the DrivAerNet++ dataset) instantly predicts its aerodynamic drag, then compares it with real cars. An AI agent lets you design in plain English, for example "make it more slippery without lowering the roof", by tweaking parameters, testing them with the model, and explaining the trade-offs. An interactive 3D viewer showing the car colored by air pressure is planned next, with aircraft support to follow.

> Predictions are machine-learning estimates for learning and exploration, not a replacement for real CFD or wind tunnel testing.

## Tech stack
- **Frontend:** React
- **Backend:** Django REST Framework (Python)
- **Database:** PostgreSQL
- **ML:** TensorFlow / Keras
- **Agent:** LLM with tool calling
- **Data:** ETL pipeline (Python)
- **DevOps:** Docker, GitHub Actions, Azure

## Status
🚧 In active development, December 2026. Roadmap: core app (v0.1) → 3D viewer (v0.2) → aircraft mode.