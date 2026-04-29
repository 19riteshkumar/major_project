from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from models import Building, Department, Meter, EnergyReading, Anomaly
from extensions import db
from datetime import datetime, timedelta
from sqlalchemy import func
import numpy as np

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    building_id = request.args.get('building_id', type=int)
    if not building_id and buildings:
        building_id = buildings[0].id

    building = Building.query.get(building_id) if building_id else None
    now = datetime.utcnow()

    stats = {
        'total_buildings': len(buildings),
        'total_departments': Department.query.count(),
        'total_meters': Meter.query.count(),
        'today_kwh': 0,
        'today_cost': 0,
        'month_kwh': 0,
        'month_cost': 0,
        'anomalies_count': 0,
    }

    if building:
        dept_ids = [d.id for d in building.departments]
        meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []

        if meter_ids:
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

            today_readings = EnergyReading.query.filter(
                EnergyReading.meter_id.in_(meter_ids),
                EnergyReading.timestamp >= today_start
            ).all()
            stats['today_kwh'] = round(sum(r.kwh for r in today_readings), 2)
            stats['today_cost'] = round(sum(r.cost for r in today_readings), 2)

            month_readings = EnergyReading.query.filter(
                EnergyReading.meter_id.in_(meter_ids),
                EnergyReading.timestamp >= month_start
            ).all()
            stats['month_kwh'] = round(sum(r.kwh for r in month_readings), 2)
            stats['month_cost'] = round(sum(r.cost for r in month_readings), 2)

            stats['anomalies_count'] = Anomaly.query.filter(
                Anomaly.meter_id.in_(meter_ids),
                Anomaly.resolved == False
            ).count()

    return render_template('dashboard/index.html',
                           buildings=buildings,
                           current_building=building,
                           stats=stats)


@dashboard_bp.route('/api/chart/daily')
@login_required
def chart_daily():
    building_id = request.args.get('building_id', type=int)
    days = request.args.get('days', 7, type=int)
    if not building_id:
        return jsonify([])

    building = Building.query.get(building_id)
    if not building:
        return jsonify([])

    now = datetime.utcnow()
    start = now - timedelta(days=days)

    dept_ids = [d.id for d in building.departments]
    meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []

    if not meter_ids:
        return jsonify([])

    readings = EnergyReading.query.filter(
        EnergyReading.meter_id.in_(meter_ids),
        EnergyReading.timestamp >= start
    ).order_by(EnergyReading.timestamp).all()

    daily = {}
    for r in readings:
        day = r.timestamp.strftime('%Y-%m-%d')
        if day not in daily:
            daily[day] = {'kwh': 0, 'cost': 0}
        daily[day]['kwh'] += r.kwh
        daily[day]['cost'] += r.cost

    result = [{'date': k, 'kwh': round(v['kwh'], 2), 'cost': round(v['cost'], 2)}
              for k, v in sorted(daily.items())]
    return jsonify(result)


@dashboard_bp.route('/api/chart/hourly')
@login_required
def chart_hourly():
    building_id = request.args.get('building_id', type=int)
    if not building_id:
        return jsonify([])

    building = Building.query.get(building_id)
    if not building:
        return jsonify([])

    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    dept_ids = [d.id for d in building.departments]
    meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []

    if not meter_ids:
        return jsonify([])

    readings = EnergyReading.query.filter(
        EnergyReading.meter_id.in_(meter_ids),
        EnergyReading.timestamp >= today_start
    ).all()

    hourly = {}
    for r in readings:
        hour = r.timestamp.hour
        if hour not in hourly:
            hourly[hour] = 0
        hourly[hour] += r.kwh

    result = [{'hour': h, 'kwh': round(kwh, 2)} for h, kwh in sorted(hourly.items())]
    return jsonify(result)


@dashboard_bp.route('/api/chart/department')
@login_required
def chart_department():
    building_id = request.args.get('building_id', type=int)
    if not building_id:
        return jsonify([])

    now = datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    departments = Department.query.filter_by(building_id=building_id).all()
    result = []
    for dept in departments:
        meter_ids = [m.id for m in dept.meters]
        if not meter_ids:
            continue
        readings = EnergyReading.query.filter(
            EnergyReading.meter_id.in_(meter_ids),
            EnergyReading.timestamp >= month_start
        ).all()
        kwh = sum(r.kwh for r in readings)
        result.append({'department': dept.name, 'kwh': round(kwh, 2)})

    return jsonify(result)


@dashboard_bp.route('/api/chart/heatmap')
@login_required
def chart_heatmap():
    building_id = request.args.get('building_id', type=int)
    if not building_id:
        return jsonify([])

    now = datetime.utcnow()
    start = now - timedelta(days=7)

    building = Building.query.get(building_id)
    if not building:
        return jsonify([])

    dept_ids = [d.id for d in building.departments]
    meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []

    if not meter_ids:
        return jsonify([])

    readings = EnergyReading.query.filter(
        EnergyReading.meter_id.in_(meter_ids),
        EnergyReading.timestamp >= start
    ).all()

    # day_of_week x hour matrix
    heatmap = {}
    for r in readings:
        dow = r.timestamp.weekday()
        hour = r.timestamp.hour
        key = f"{dow}-{hour}"
        if key not in heatmap:
            heatmap[key] = []
        heatmap[key].append(r.kwh)

    result = []
    for key, values in heatmap.items():
        dow, hour = key.split('-')
        result.append({
            'day': int(dow),
            'hour': int(hour),
            'kwh': round(float(np.mean(values)), 2)
        })

    return jsonify(result)


@dashboard_bp.route('/api/chart/monthly_comparison')
@login_required
def chart_monthly_comparison():
    building_id = request.args.get('building_id', type=int)
    if not building_id:
        return jsonify([])

    building = Building.query.get(building_id)
    if not building:
        return jsonify([])

    dept_ids = [d.id for d in building.departments]
    meter_ids = [m.id for m in Meter.query.filter(Meter.department_id.in_(dept_ids)).all()] if dept_ids else []

    if not meter_ids:
        return jsonify([])

    now = datetime.utcnow()
    result = []

    for i in range(6):
        month_start = (now.replace(day=1) - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)

        readings = EnergyReading.query.filter(
            EnergyReading.meter_id.in_(meter_ids),
            EnergyReading.timestamp >= month_start,
            EnergyReading.timestamp < month_end
        ).all()

        kwh = sum(r.kwh for r in readings)
        cost = sum(r.cost for r in readings)
        result.append({
            'month': month_start.strftime('%b %Y'),
            'kwh': round(kwh, 2),
            'cost': round(cost, 2)
        })

    result.reverse()
    return jsonify(result)
