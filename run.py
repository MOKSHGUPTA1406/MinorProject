import os
from dotenv import load_dotenv

# Load .env before the app reads os.environ
load_dotenv(os.path.join(os.path.dirname(__file__), 'gruha_alankara', '.env'))

from gruha_alankara.app import create_app, socketio

app = create_app()

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
