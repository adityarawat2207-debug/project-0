# MindCare - Your AI-Powered Mental Health Companion

MindCare is an AI-powered chatbot designed to provide accessible and empathetic mental health support. It offers a safe space for users to express their thoughts and feelings, and provides resources and exercises to help them manage their mental well-being.

## Features

*   **Empathetic Conversations:** MindCare uses a powerful language model to engage in natural and supportive conversations.
*   **Sentiment Analysis:** The chatbot can understand the user's emotional state and tailor its responses accordingly.
*   **Guided Meditations:** MindCare offers a selection of guided meditation exercises to help users relax and de-stress.
*   **Crisis Support:** The chatbot provides easy access to crisis support information and resources.

## Tech Stack

*   **Frontend:** HTML, CSS, JavaScript
*   **Backend:** Python, Flask
*   **AI:** Hugging Face Transformers, NLTK

## Getting Started

### Prerequisites

*   Python 3.8+
*   pip
*   Node.js (for potential future frontend development)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/mindcare.git
    cd mindcare
    ```

2.  **Set up the backend:**
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

3.  **Set up the frontend:**
    No installation is required for the frontend. Simply open the `frontend/index.html` file in your browser.

### Configuration

The backend requires a secret key for session management. For development, a default key is provided. For production, you should set a strong, random secret key as an environment variable:

```bash
export SECRET_KEY='your-super-secret-key'
```

You can also configure the allowed CORS origins:

```bash
export CORS_ORIGINS='http://your-frontend-domain.com'
```

### Running the Application

**Development:**

To run the backend in development mode, use the Flask CLI:

```bash
cd backend
export FLASK_APP=app.py
flask run
```

The backend will be available at `http://localhost:5000`.

**Production:**

For production, it is recommended to use a WSGI server like Gunicorn:

```bash
cd backend
gunicorn --bind 0.0.0.0:5000 'app:app'
```

## Architectural Notes

This application is designed as a functional proof-of-concept. While it is a complete full-stack application, there are important architectural considerations to be aware of before deploying it in a high-traffic production environment.

### Scalability

The most significant limitation is that the AI model (`DialoGPT-medium`) is loaded directly into memory by the Flask web server. In a production environment using a WSGI server like Gunicorn with multiple worker processes, each worker would load its own copy of the model. This would lead to extremely high memory consumption and is not a scalable solution.

### A More Scalable Architecture

For a true production-grade, scalable solution, the architecture should be refactored into a microservices-based approach:

1.  **Frontend Service:** The existing static frontend.
2.  **Web/API Service:** The Flask backend, responsible for handling user requests, session management, and business logic, but *without* the AI model.
3.  **Inference Service:** A dedicated service that hosts the AI model. The Flask backend would make API calls to this service to get model predictions. This service could be built with a high-performance framework like FastAPI or TorchServe and scaled independently.

This decoupled architecture would allow for much more efficient resource management and scalability.
