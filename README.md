# GeoStockLive Backend

This is the backend for the GeoStockLive project. It is built using Python and FastAPI.

## Prerequisites

Before you can run this project locally, ensure you have the following installed on your machine:

- **Python 3.8+**: Download from [python.org](https://www.python.org/downloads/)
- **Git**: Download from [git-scm.com](https://git-scm.com/downloads)

## Installation

Follow these steps to set up the project on your local machine:

1. **Clone the repository:**
   ```bash
   git clone <YOUR-REPO-URL-HERE>
   cd GeoStockLive_backend
   ```

2. **Create a virtual environment:**
   This isolates the project dependencies from your global Python environment.
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment:**
   - On **Windows (PowerShell)**:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - On **Windows (Command Prompt)**:
     ```cmd
     .\.venv\Scripts\activate.bat
     ```
   - On **macOS and Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up Environment Variables:**
   Create a new file named `.env` in the root directory and add any necessary environment variables. You can refer to the application code or team documentation for required keys. For testing, you can use:
   ```env
   MY_ENV_VAR=HelloFromEnv
   ```

## Running the Application

Once everything is installed and the virtual environment is active, you can start the FastAPI development server:

```bash
fastapi dev main.py
```

Alternatively, you can run it using Uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will now be accessible at `http://127.0.0.1:8000/`.

## API Documentation

FastAPI automatically generates interactive API documentation. While the server is running, you can access these by visiting:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Troubleshooting

- If you encounter a `ModuleNotFoundError` for `pydantic_core`, make sure you install inside testing virtual environments using:
  ```bash
  pip install --upgrade --force-reinstall pydantic pydantic-core
  ```
- If your execution policies on Windows PowerShell block you from running `Activate.ps1`, you may need to run this command as Administrator first: `Set-ExecutionPolicy Unrestricted -Scope CurrentUser`.

## Stopping the Application

To stop the server, press `Ctrl + C` in your terminal. You can safely deactivate the virtual environment when you are done by typing:

```bash
deactivate
```
