from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from app.models import db, DeepfakeDetection, Alert
from app.utils.deepfake_detector import detector
from app import socketio

deepfake_bp = Blueprint('deepfake', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'mkv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@deepfake_bp.route('/detect', methods=['POST'])
@jwt_required()
def detect_deepfake():
    """Detect deepfake in uploaded file"""
    user_id = get_jwt_identity()
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
    unique_filename = timestamp + filename
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(file_path)
    
    try:
        # Determine file type
        extension = filename.rsplit('.', 1)[1].lower()
        file_type = 'video' if extension in ['mp4', 'avi', 'mov', 'mkv'] else 'image'
        
        # Emit progress
        socketio.emit('detection_progress', {
            'status': 'processing',
            'message': f'Analyzing {file_type}...'
        })
        
        # Detect deepfake
        if file_type == 'image':
            result = detector.detect_image(file_path)
        else:
            result = detector.detect_video(file_path)
        
        # Save to database
        detection = DeepfakeDetection(
            user_id=user_id,
            filename=filename,
            file_path=file_path,
            file_type=file_type,
            confidence_real=result['confidence_real'],
            confidence_fake=result['confidence_fake'],
            is_deepfake=result['is_deepfake'],
            processing_time=result['processing_time']
        )
        db.session.add(detection)
        
        # Create alert if deepfake detected
        if result['is_deepfake']:
            severity = 'critical' if result['confidence_fake'] > 0.8 else 'high'
            alert = Alert(
                alert_type='deepfake',
                severity=severity,
                message=f'Deepfake detected in {filename} with {result["confidence_fake"]:.2%} confidence',
                user_id=user_id,
                detection_id=detection.id
            )
            db.session.add(alert)
            
            # Emit alert to admin dashboard
            socketio.emit('new_alert', {
                'alert_type': 'deepfake',
                'severity': severity,
                'message': alert.message,
                'username': detection.user.username
            })
        
        db.session.commit()
        
        # Emit completion
        socketio.emit('detection_progress', {
            'status': 'completed',
            'message': 'Analysis complete'
        })
        
        return jsonify({
            'success': True,
            'detection': detection.to_dict(),
            'result': result
        }), 200
        
    except Exception as e:
        # Clean up file on error
        if os.path.exists(file_path):
            os.remove(file_path)
        
        socketio.emit('detection_progress', {
            'status': 'error',
            'message': str(e)
        })
        
        return jsonify({'error': str(e)}), 500

@deepfake_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    """Get user's detection history"""
    user_id = get_jwt_identity()
    detections = DeepfakeDetection.query.filter_by(user_id=user_id).order_by(DeepfakeDetection.created_at.desc()).limit(50).all()
    
    return jsonify({
        'detections': [d.to_dict() for d in detections]
    }), 200

