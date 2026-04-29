from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import Building, Department, Meter, EnergyReading
from extensions import db
from utils.energy_utils import simulate_meter_data
from datetime import datetime

energy_bp = Blueprint('energy', __name__, url_prefix='/energy')


@energy_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    return render_template('energy/index.html', buildings=buildings)


@energy_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_reading():
    if not current_user.is_manager():
        flash('Access denied', 'danger')
        return redirect(url_for('energy.index'))

    meters = Meter.query.all()
    if request.method == 'POST':
        meter = Meter.query.get(request.form['meter_id'])
        if not meter:
            flash('Invalid meter', 'danger')
            return redirect(url_for('energy.add_reading'))

        building = meter.department.building
        is_peak = 9 <= datetime.utcnow().hour <= 18
        tariff = building.peak_tariff_rate if is_peak else building.tariff_rate
        kwh = float(request.form['kwh'])

        reading = EnergyReading(
            meter_id=meter.id,
            timestamp=datetime.strptime(request.form.get('timestamp', ''), '%Y-%m-%dT%H:%M') if request.form.get('timestamp') else datetime.utcnow(),
            kwh=kwh,
            voltage=float(request.form.get('voltage', 230)),
            current=float(request.form.get('current', 0)),
            cost=round(kwh * tariff, 4),
            is_peak_hour=is_peak
        )
        db.session.add(reading)
        db.session.commit()
        flash('Reading added successfully', 'success')
        return redirect(url_for('energy.index'))

    return render_template('energy/add.html', meters=meters)


@energy_bp.route('/simulate', methods=['POST'])
@login_required
def simulate():
    if not current_user.is_manager():
        flash('Access denied', 'danger')
        return redirect(url_for('energy.index'))

    building_id = request.form.get('building_id', type=int)
    days = request.form.get('days', 30, type=int)

    building = Building.query.get(building_id)
    if not building:
        flash('Building not found', 'danger')
        return redirect(url_for('energy.index'))

    total = 0
    for dept in building.departments:
        for meter in dept.meters:
            # Clear old readings
            EnergyReading.query.filter_by(meter_id=meter.id).delete()
            count = simulate_meter_data(meter, building, days=days)
            total += count

    flash(f'Simulated {total} readings for {building.name}', 'success')
    return redirect(url_for('energy.index'))


@energy_bp.route('/readings/<int:meter_id>')
@login_required
def meter_readings(meter_id):
    meter = Meter.query.get_or_404(meter_id)
    page = request.args.get('page', 1, type=int)
    readings = EnergyReading.query.filter_by(meter_id=meter_id)\
        .order_by(EnergyReading.timestamp.desc())\
        .paginate(page=page, per_page=50)
    return render_template('energy/readings.html', meter=meter, readings=readings)
