from app.models import TepRun, AlarmEvent, Incident, ReadinessAssessment, SensorObservation


def get_overview_summary():
    return {
        'total_runs': TepRun.query.count(),
        'total_observations': SensorObservation.query.count(),
        'total_alarms': AlarmEvent.query.count(),
        'total_incidents': Incident.query.count(),
        'latest_readiness': ReadinessAssessment.query.order_by(ReadinessAssessment.created_at.desc()).first(),
    }
