from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app.models import db, SecureBrowserLog, Alert
from app.utils.secure_browser import browser_manager
from app import socketio

secure_browser_bp = Blueprint('secure_browser', __name__)

@secure_browser_bp.route('/analyze', methods=['POST'])
@jwt_required()
def analyze_url():
    """Analyze URL and create secure browser session"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    # Analyze URL
    threat_level, indicators = browser_manager.analyze_url(url)
    
    # Determine if malware detected
    malware_detected = threat_level == 'dangerous' or any('malware' in ind.lower() for ind in indicators)
    
    # Create browser log
    browser_log = SecureBrowserLog(
        user_id=user_id,
        url=url,
        status='pending',
        threat_level=threat_level,
        malware_detected=malware_detected,
        suspicious_indicators=', '.join(indicators) if indicators else None
    )
    db.session.add(browser_log)
    db.session.commit()
    
    # Create secure container if Docker is available
    container_id = None
    if browser_manager.is_docker_available() and threat_level != 'dangerous':
        try:
            container_id = browser_manager.create_browser_container(url)
            if container_id:
                browser_log.container_id = container_id
                browser_log.status = 'running'
                db.session.commit()
        except Exception as e:
            print(f"Error creating container: {e}")
    
    # Create alert if suspicious or dangerous
    if threat_level in ['suspicious', 'dangerous']:
        severity = 'critical' if threat_level == 'dangerous' else 'high'
        alert = Alert(
            alert_type='suspicious_url',
            severity=severity,
            message=f'{threat_level.upper()} URL detected: {url}. Indicators: {", ".join(indicators)}',
            user_id=user_id,
            browser_log_id=browser_log.id
        )
        db.session.add(alert)
        db.session.commit()
        
        # Emit alert
        socketio.emit('new_alert', {
            'alert_type': 'suspicious_url',
            'severity': severity,
            'message': alert.message,
            'username': browser_log.user.username
        })
    
    return jsonify({
        'success': True,
        'browser_log': browser_log.to_dict(),
        'container_id': container_id,
        'threat_level': threat_level,
        'indicators': indicators,
        'docker_available': browser_manager.is_docker_available()
    }), 200

@secure_browser_bp.route('/stop-container', methods=['POST'])
@jwt_required()
def stop_container():
    """Stop a browser container"""
    data = request.get_json()
    container_id = data.get('container_id')
    
    if not container_id:
        return jsonify({'error': 'Container ID required'}), 400
    
    success = browser_manager.stop_container(container_id)
    
    if success:
        # Update log
        browser_log = SecureBrowserLog.query.filter_by(container_id=container_id).first()
        if browser_log:
            browser_log.status = 'completed'
            browser_log.completed_at = datetime.utcnow()
            db.session.commit()
    
    return jsonify({'success': success}), 200 if success else 500

@secure_browser_bp.route('/logs', methods=['GET'])
@jwt_required()
def get_logs():
    """Get user's browser logs"""
    user_id = get_jwt_identity()
    logs = SecureBrowserLog.query.filter_by(user_id=user_id).order_by(SecureBrowserLog.started_at.desc()).limit(50).all()
    
    return jsonify({
        'logs': [log.to_dict() for log in logs]
    }), 200

