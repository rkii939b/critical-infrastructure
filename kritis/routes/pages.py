from flask import Blueprint, render_template
from .utils import get_overview_summary
from .models import TepRun, AlarmEvent, Incident, SimulationRun, ReadinessAssessment

pages_bp = Blueprint('pages', __name__)


@pages_bp.route('/')
def index():
    summary = get_overview_summary()
    return render_template('index.html', summary=summary)


@pages_bp.route('/alarms')
def alarms():
    alarms = AlarmEvent.query.order_by(AlarmEvent.created_at.desc()).limit(200).all()
    return render_template('alarms.html', alarms=alarms)


@pages_bp.route('/incidents')
def incidents():
    incidents = Incident.query.order_by(Incident.created_at.desc()).all()
    return render_template('incidents.html', incidents=incidents)


@pages_bp.route('/dependencies')
def dependencies():
    return render_template('dependencies.html')


@pages_bp.route('/simulation')
def simulation():
    simulations = SimulationRun.query.order_by(SimulationRun.started_at.desc()).limit(20).all()
    return render_template('simulation.html', simulations=simulations)


@pages_bp.route('/readiness')
def readiness():
    return render_template('readiness.html')


@pages_bp.route('/bpmn')
def bpmn():
    return render_template('bpmn.html')
