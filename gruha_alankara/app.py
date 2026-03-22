from flask import Flask
from .extensions import db, login_manager, socketio, csrf
import os

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'gruha-alankara-secret-2024')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gruha_alankara.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
    app.config['OUTPUT_FOLDER'] = os.path.join(app.root_path, 'static', 'outputs')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    
    from gruha_alankara.models.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    socketio.init_app(app, cors_allowed_origins="*")
    csrf.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access Gruha Alankara.'
    login_manager.login_message_category = 'info'

    from gruha_alankara.routes.auth import auth_bp
    from gruha_alankara.routes.main import main_bp
    from gruha_alankara.routes.design import design_bp
    from gruha_alankara.routes.chat import chat_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(design_bp)
    app.register_blueprint(chat_bp)

    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
