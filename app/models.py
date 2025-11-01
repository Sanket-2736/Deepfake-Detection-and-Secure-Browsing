from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat()
        }

class DeepfakeDetection(db.Model):
    __tablename__ = 'deepfake_detections'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)  
    confidence_real = db.Column(db.Float, nullable=False)
    confidence_fake = db.Column(db.Float, nullable=False)
    is_deepfake = db.Column(db.Boolean, nullable=False)
    processing_time = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='detections')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username,
            'filename': self.filename,
            'file_type': self.file_type,
            'confidence_real': round(self.confidence_real, 4),
            'confidence_fake': round(self.confidence_fake, 4),
            'is_deepfake': self.is_deepfake,
            'processing_time': round(self.processing_time, 2),
            'created_at': self.created_at.isoformat()
        }

class SecureBrowserLog(db.Model):
    __tablename__ = 'secure_browser_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    url = db.Column(db.String(1000), nullable=False)
    container_id = db.Column(db.String(255))
    status = db.Column(db.String(50), nullable=False)  
    threat_level = db.Column(db.String(20), nullable=False) 
    malware_detected = db.Column(db.Boolean, default=False)
    suspicious_indicators = db.Column(db.Text)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    user = db.relationship('User', backref='browser_logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username,
            'url': self.url,
            'container_id': self.container_id,
            'status': self.status,
            'threat_level': self.threat_level,
            'malware_detected': self.malware_detected,
            'suspicious_indicators': self.suspicious_indicators,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class Alert(db.Model):
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(50), nullable=False) 
    severity = db.Column(db.String(20), nullable=False) 
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    detection_id = db.Column(db.Integer, db.ForeignKey('deepfake_detections.id'), nullable=True)
    browser_log_id = db.Column(db.Integer, db.ForeignKey('secure_browser_logs.id'), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='alerts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'message': self.message,
            'user_id': self.user_id,
            'username': self.user.username if self.user else 'System',
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat()
        }

