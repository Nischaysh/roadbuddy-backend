# 🚗 RoadBuddy Backend API — Step-by-Step Setup Guide

Welcome to the **RoadBuddy Backend API**! This backend is built using **FastAPI** (Python) and **MongoDB** (NoSQL Database). It handles user/helper registrations, secure logins, real-time chat, WebSocket-based location tracking, ratings, and push notifications.

This guide is designed for **beginners and college students**. Follow these steps in order to get the backend running on your computer.

---

## 🛠️ Step 1: Install Prerequisites

Before starting, you must install Python and MongoDB on your computer.

### A. Install Python (Version 3.10 or 3.11 recommended)
1. **Windows**: 
   - Download the installer from the [Official Python Website](https://www.python.org/downloads/).
   - **CRITICAL**: Check the box that says **"Add Python to PATH"** before clicking install.
2. **macOS**:
   - Download the macOS installer from the official website, or install it using Homebrew:
     ```bash
     brew install python@3.11
     ```
3. **Linux (Ubuntu/Debian)**:
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip python3-venv -y
   ```

### B. Setup MongoDB (Choose 1 of the following options)

#### Option 1: MongoDB Atlas (Cloud Database - Recommended)
1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) and sign up for a free account.
2. Create a new **Free Shared Cluster**.
3. Create a database user (write down the username and password).
4. **IMPORTANT**: Go to **Network Access** → Click **"Add IP Address"** → select **"Allow Access from Anywhere"** (or add `0.0.0.0/0`). *If you skip this step, your server will fail to connect with an SSL alert error.*
5. Click **"Connect"** → select **"Drivers"** → copy the connection string. It will look like this:
   `mongodb+srv://<username>:<password>@cluster.mongodb.net/?retryWrites=true&w=majority`

#### Option 2: Local MongoDB Server
1. Download and install [MongoDB Community Server](https://www.mongodb.com/try/download/community) and [MongoDB Compass](https://www.mongodb.com/products/tools/compass) (a visual database viewer).
2. Start the local MongoDB service on your machine.
3. Your local connection string will be: `mongodb://localhost:27017`

---

## ⚙️ Step 2: Project Installation & Configuration

Open your terminal (macOS/Linux) or Command Prompt / PowerShell (Windows) and run the following commands:

### 1. Navigate to the project directory
```bash
cd roadbuddy-backend
```

### 2. Create a Virtual Environment (venv)
A virtual environment keeps the project dependencies isolated from the rest of your computer.
```bash
python3 -m venv venv
```
*(If on Windows, you can type `python -m venv venv` instead)*

### 3. Activate the Virtual Environment
You must activate it **every time** you open a new terminal window to run the backend:
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```
- **Windows Command Prompt (cmd)**:
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Windows PowerShell**:
  ```powershell
  venv\Scripts\activate.ps1
  ```
*(Once activated, you will see `(venv)` prepended to your command prompt)*

### 4. Install Dependencies
Install all required libraries pinned in the requirements list:
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables (`.env`)
1. Create a copy of the example environment file:
   - **macOS / Linux**: `cp .env.example .env`
   - **Windows**: `copy .env.example .env`
2. Open the newly created `.env` file in your favorite text editor (VS Code, Notepad, etc.) and update the values:
   - Set `MONGODB_URL` to your Atlas or Local connection string (remember to replace `<password>` with your database user password).
   - Change `SECRET_KEY` to any long random string (e.g., `my_secret_key_123456_roadbuddy`).
   - Leave the rest of the values default for now.

---

## 🚀 Step 3: Run the Backend API Server

With your virtual environment activated, start the Uvicorn web server:
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- `--host 0.0.0.0`: Allows other devices (like your physical phone running the Flutter app on the same Wi-Fi network) to connect to the backend.
- `--port 8000`: Runs the server on port 8000.
- `--reload`: Auto-reloads the server whenever you edit the python source code.

**Expected Terminal Output:**
```text
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
Connected to MongoDB successfully!
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

## 🔍 Step 4: Interact with API Swagger Documentation

Once the server is running, you can view, test, and execute all API endpoints directly from your browser!
- **Interactive Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Alternative ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

You can click on any route (like `/auth/register-user`), click **"Try it out"**, fill in the JSON body, and click **"Execute"** to see live server database responses!

---

## 📂 Project Directory Breakdown

- `app/main.py`: Entrypoint file containing setup, CORS config, and API router imports.
- `app/core/`: Contains system configuration (`config.py`), database dependencies (`dependencies.py`), and security encryption logic (`security.py`).
- `app/database/mongo.py`: Database client builder and collection lifespan handlers.
- `app/features/`: Contains feature modules (auth, users, helpers, requests, chat, ratings, locations, notifications). Each module has:
  - `router.py`: API route endpoints.
  - `schemas.py`: Pydantic validation payload formats.
  - `service.py`: Business logic, database queries, and notifications.
- `requirements.txt`: List of Python packages to install.
- `scratch/`: Integration testing folder containing python validation scripts.

---

## 🚨 Troubleshooting

1. **`uvicorn: command not found`**:
   Ensure you have activated the virtual environment (`source venv/bin/activate`) **before** running the server.
2. **`pymongo.errors.ConfigurationError: ... SSL handshake failed`**:
   Your current IP address is not whitelisted in MongoDB Atlas. Go to the Atlas console → Network Access → Add IP → Add `0.0.0.0/0` (Allow access from anywhere).
3. **Database password error**:
   If your password contains special characters (like `@`, `:`, `/`), URL-encode them, or create a simple password containing only letters and numbers.
