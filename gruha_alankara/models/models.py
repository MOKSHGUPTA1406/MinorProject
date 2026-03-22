from gruha_alankara.extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    designs = db.relationship('DesignProject', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class DesignProject(db.Model):
    __tablename__ = 'design_projects'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), default='Untitled Design')
    original_image = db.Column(db.String(300), nullable=False)
    style = db.Column(db.String(100), nullable=False)
    room_type = db.Column(db.String(100))
    lighting = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    report_path = db.Column(db.String(300))
    versions = db.relationship('DesignVersion', backref='project', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'original_image': self.original_image,
            'style': self.style,
            'room_type': self.room_type,
            'lighting': self.lighting,
            'created_at': self.created_at.isoformat(),
            'status': self.status,
            'report_path': self.report_path,
            'versions': [v.to_dict() for v in self.versions]
        }


class DesignVersion(db.Model):
    __tablename__ = 'design_versions'
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('design_projects.id'), nullable=False)
    version_number = db.Column(db.Integer, default=1)
    generated_image = db.Column(db.String(300))
    style = db.Column(db.String(100))
    feedback = db.Column(db.Text)
    prompt_used = db.Column(db.Text)
    analysis_data = db.Column(db.Text)  # JSON string
    furniture_recs = db.Column(db.Text)  # JSON string
    budget_data = db.Column(db.Text)    # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    report_path = db.Column(db.String(300))

    def get_analysis(self):
        return json.loads(self.analysis_data) if self.analysis_data else {}

    def get_furniture_recs(self):
        return json.loads(self.furniture_recs) if self.furniture_recs else []

    def get_budget(self):
        return json.loads(self.budget_data) if self.budget_data else {}

    def to_dict(self):
        return {
            'id': self.id,
            'version_number': self.version_number,
            'generated_image': self.generated_image,
            'style': self.style,
            'feedback': self.feedback,
            'analysis': self.get_analysis(),
            'furniture_recs': self.get_furniture_recs(),
            'budget': self.get_budget(),
            'created_at': self.created_at.isoformat(),
            'report_path': self.report_path
        }
