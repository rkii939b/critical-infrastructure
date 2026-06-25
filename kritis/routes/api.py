from flask import Blueprint, jsonify, request
from .models import TepRun, AlarmEvent, Incident, InfrastructureComponent, ReadinessQuestion

api_bp = Blueprint('api', __name__)


@api_bp.route('/health')
def health():
    return jsonify({'status': 'ok', 'service': 'kritis-alarm-lab'})


@api_bp.route('/dataset/summary')
def dataset_summary():
    return jsonify({
        'files_loaded': None,
        'runs': TepRun.query.count(),
        'sensor_observations': None,
        'variables': None,
        'alarms': AlarmEvent.query.count(),
        'incidents': Incident.query.count(),
    })


@api_bp.route('/runs')
def runs():
    return jsonify([{'id': run.id, 'run_id': run.run_id, 'dataset_role': run.dataset_role} for run in TepRun.query.limit(200).all()])


@api_bp.route('/variables')
def variables():
    return jsonify([{'id': v.id, 'variable_name': v.variable_name, 'component_key': v.component_key} for v in AlarmEvent.query.join(TepRun).limit(200).all()])


@api_bp.route('/alarms')
def alarms():
    query = AlarmEvent.query
    role = request.args.get('role')
    if role:
        query = query.join(TepRun).filter(TepRun.dataset_role == role)
    alarms = query.limit(200).all()
    return jsonify([{
        'id': a.id,
        'run_id': a.run_id,
        'time_step': a.time_step,
        'component_key': a.component_key,
        'alarm_type': a.alarm_type,
        'severity': a.severity,
        'message': a.message,
        'duplicate': a.is_duplicate,
    } for a in alarms])


@api_bp.route('/incidents')
def incidents():
    incidents = Incident.query.order_by(Incident.created_at.desc()).limit(100).all()
    return jsonify([{
        'id': i.id,
        'title': i.title,
        'severity': i.severity,
        'status': i.status,
        'raw_alarm_count': i.raw_alarm_count,
        'unique_alarm_count': i.unique_alarm_count,
        'explanation': i.explanation,
        'created_at': i.created_at.isoformat(),
    } for i in incidents])


@api_bp.route('/dependencies')
def dependencies():
    components = InfrastructureComponent.query.all()
    return jsonify([{
        'key': c.component_key,
        'display_name': c.display_name,
        'sector': c.sector,
    } for c in components])


@api_bp.route('/readiness/questions')
def readiness_questions():
    questions = ReadinessQuestion.query.all()
    return jsonify([{
        'id': q.id,
        'question_key': q.question_key,
        'question_text': q.question_text,
        'category': q.category,
        'weight': q.weight,
    } for q in questions])
