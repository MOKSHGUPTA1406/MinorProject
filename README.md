# Gruha Alankara 🏠

An AI-powered interior design web application built with Flask. Upload a photo of your room and get AI-generated redesign suggestions.

## Features

- 🔐 User authentication (Register / Login / Logout)
- 📸 Upload room photos for AI-powered redesign
- 🎨 Multiple design style options
- 💬 Real-time chat with Socket.IO
- 📄 PDF report generation

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

## Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/MOKSHGUPTA1406/MinorProject.git
cd MinorProject/gruha_alankara
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

- **Windows:**
  ```bash
  .venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the `gruha_alankara` directory:

```env
SECRET_KEY=your-secret-key
```

### 5. Run the application

```bash
python -m flask --app app:create_app run --debug --host 0.0.0.0 --port 5000
```

Or create a `run.py` in the **parent** directory:

```python
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), 'gruha_alankara', '.env'))

from gruha_alankara.app import create_app, socketio

app = create_app()

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
```

Then run:

```bash
cd ..
python run.py
```

### 6. Open in browser

Visit [http://localhost:5000](http://localhost:5000)

## Project Structure

```
gruha_alankara/
├── app.py              # App factory
├── extensions.py       # Flask extensions
├── requirements.txt    # Python dependencies
├── models/             # Database models
├── routes/             # Route blueprints
├── static/             # CSS, JS, images
├── templates/          # Jinja2 HTML templates
└── utils/              # Utility functions
```

## Tech Stack

- **Backend:** Flask, Flask-SQLAlchemy, Flask-Login, Flask-SocketIO
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **AI:** Image generation via external APIs
