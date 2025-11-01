from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, User, DeepfakeDetection, SecureBrowserLog, Alert
from sqlalchemy import func, case

admin_bp = Blueprint('admin', __name__)

def check_admin():
    """Check if current user is admin"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.is_admin

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Get admin dashboard statistics"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Deepfake detection stats
    total_detections = DeepfakeDetection.query.count()
    deepfakes_detected = DeepfakeDetection.query.filter_by(is_deepfake=True).count()
    
    # Average confidence
    avg_real = db.session.query(func.avg(DeepfakeDetection.confidence_real)).scalar() or 0
    avg_fake = db.session.query(func.avg(DeepfakeDetection.confidence_fake)).scalar() or 0
    
    # Detection over time (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_detections = DeepfakeDetection.query.filter(DeepfakeDetection.created_at >= seven_days_ago).all()
    
    # Browser stats
    total_browser_sessions = SecureBrowserLog.query.count()
    suspicious_urls = SecureBrowserLog.query.filter(SecureBrowserLog.threat_level.in_(['suspicious', 'dangerous'])).count()
    
    # Alert stats
    total_alerts = Alert.query.count()
    unread_alerts = Alert.query.filter_by(is_read=False).count()
    critical_alerts = Alert.query.filter_by(severity='critical').count()
    
    # User stats
    total_users = User.query.count()
    admin_users = User.query.filter_by(is_admin=True).count()
    
    # Detection frequency by day
    detections_by_day = {}
    for detection in recent_detections:
        day = detection.created_at.date()
        detections_by_day[day.isoformat()] = detections_by_day.get(day.isoformat(), 0) + 1
    
    return jsonify({
        'deepfake_stats': {
            'total_detections': total_detections,
            'deepfakes_detected': deepfakes_detected,
            'deepfake_rate': round(deepfakes_detected / total_detections * 100, 2) if total_detections > 0 else 0,
            'avg_confidence_real': round(float(avg_real), 4),
            'avg_confidence_fake': round(float(avg_fake), 4),
            'detections_by_day': detections_by_day
        },
        'browser_stats': {
            'total_sessions': total_browser_sessions,
            'suspicious_urls': suspicious_urls,
            'suspicious_rate': round(suspicious_urls / total_browser_sessions * 100, 2) if total_browser_sessions > 0 else 0
        },
        'alert_stats': {
            'total_alerts': total_alerts,
            'unread_alerts': unread_alerts,
            'critical_alerts': critical_alerts
        },
        'user_stats': {
            'total_users': total_users,
            'admin_users': admin_users,
            'regular_users': total_users - admin_users
        }
    }), 200

@admin_bp.route('/detections', methods=['GET'])
@jwt_required()
def get_all_detections():
    """Get all deepfake detections"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    limit = request.args.get('limit', 100, type=int)
    detections = DeepfakeDetection.query.order_by(DeepfakeDetection.created_at.desc()).limit(limit).all()
    
    return jsonify({
        'detections': [d.to_dict() for d in detections]
    }), 200

@admin_bp.route('/browser-logs', methods=['GET'])
@jwt_required()
def get_all_browser_logs():
    """Get all browser logs"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    limit = request.args.get('limit', 100, type=int)
    logs = SecureBrowserLog.query.order_by(SecureBrowserLog.started_at.desc()).limit(limit).all()
    
    return jsonify({
        'logs': [log.to_dict() for log in logs]
    }), 200

@admin_bp.route('/alerts', methods=['GET'])
@jwt_required()
def get_alerts():
    """Get all alerts"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    limit = request.args.get('limit', 100, type=int)
    alerts = Alert.query.order_by(Alert.created_at.desc()).limit(limit).all()
    
    return jsonify({
        'alerts': [a.to_dict() for a in alerts]
    }), 200

@admin_bp.route('/alerts/<int:alert_id>/read', methods=['POST'])
@jwt_required()
def mark_alert_read(alert_id):
    """Mark an alert as read"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    alert = Alert.query.get(alert_id)
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    alert.is_read = True
    db.session.commit()
    
    return jsonify({'success': True}), 200

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    """Get all users"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = User.query.all()
    
    return jsonify({
        'users': [u.to_dict() for u in users]
    }), 200

@admin_bp.route('/users/<int:user_id>/disable', methods=['POST'])
@jwt_required()
def disable_user(user_id):
    """Disable a user account (mock - in production, add an active flag)"""
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.is_admin:
        return jsonify({'error': 'Cannot disable admin user'}), 400
    
    # In production, add an 'active' field to disable users
    # For now, just return success
    return jsonify({'success': True, 'message': 'User disabled (mock operation)'}), 200

