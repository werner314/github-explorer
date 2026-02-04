from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class ProfileNote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    github_username = db.Column(db.String(150), nullable=False, index=True)
    private_note = db.Column(db.Text, nullable=True)
    last_updated = db.Column(db.DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Foreign Key to User
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Ensure one note per candidate per user
    __table_args__ = (db.UniqueConstraint('user_id', 'github_username', name='_user_candidate_uc'),)

    def __repr__(self):
        return f'<ProfileNote {self.github_username} by User {self.user_id}>'
