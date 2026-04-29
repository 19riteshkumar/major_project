from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import Building, Department, Meter, Anomaly
from extensions import db
from utils.energy_utils import detect_anomalies

anomaly_bp = Blueprint('anomaly', __name__, url_prefix='/anomaly')


@anomaly_bp.route('/')
@login_required
def index():
    building_id = request.args.get('building_id', type=int)
    buildings = Building.query.all()

    anomalies = []
    if building_id:
        building = Building.query.get(building_id)
        if building:
            dept_ids = [d.id for d in building.departments]
            meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []
            if meter_ids:
                anomalies = Anomaly.query.filter(
                    Anomaly.meter_id.in_(meter_ids)
                ).order_by(Anomaly.detected_at.desc()).limit(100).all()
    else:
        anomalies = Anomaly.query.order_by(Anomaly.detected_at.desc()).limit(100).all()

    return render_template('anomaly/index.html', anomalies=anomalies, buildings=buildings, selected_building=building_id)


@anomaly_bp.route('/scan', methods=['POST'])
@login_required
def scan():
    building_id = request.form.get('building_id', type=int)
    if not building_id:
        flash('Select a building', 'warning')
        return redirect(url_for('anomaly.index'))

    building = Building.query.get(building_id)
    if not building:
        flash('Building not found', 'danger')
        return redirect(url_for('anomaly.index'))

    total = 0
    for dept in building.departments:
        for meter in dept.meters:
            found = detect_anomalies(meter.id)
            total += len(found)

    flash(f'Scan complete: {total} new anomalies detected', 'info')
    return redirect(url_for('anomaly.index', building_id=building_id))


@anomaly_bp.route('/<int:id>/resolve', methods=['POST'])
@login_required
def resolve(id):
    anomaly = Anomaly.query.get_or_404(id)
    anomaly.resolved = True
    db.session.commit()
    flash('Anomaly marked as resolved', 'success')
    return redirect(url_for('anomaly.index'))
