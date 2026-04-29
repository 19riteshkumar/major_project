from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Building, Department, Meter
from extensions import db

buildings_bp = Blueprint('buildings', __name__, url_prefix='/buildings')


@buildings_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    return render_template('buildings/index.html', buildings=buildings)


@buildings_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_manager():
        flash('Access denied', 'danger')
        return redirect(url_for('buildings.index'))
    if request.method == 'POST':
        building = Building(
            name=request.form['name'],
            address=request.form.get('address', ''),
            building_type=request.form.get('building_type', 'office'),
            tariff_rate=float(request.form.get('tariff_rate', 0.12)),
            peak_tariff_rate=float(request.form.get('peak_tariff_rate', 0.20))
        )
        db.session.add(building)
        db.session.commit()
        flash('Building added successfully', 'success')
        return redirect(url_for('buildings.index'))
    return render_template('buildings/add.html')


@buildings_bp.route('/<int:id>')
@login_required
def detail(id):
    building = Building.query.get_or_404(id)
    departments = Department.query.filter_by(building_id=id).all()
    return render_template('buildings/detail.html', building=building, departments=departments)


@buildings_bp.route('/<int:id>/department/add', methods=['POST'])
@login_required
def add_department(id):
    if not current_user.is_manager():
        flash('Access denied', 'danger')
        return redirect(url_for('buildings.detail', id=id))
    building = Building.query.get_or_404(id)
    dept = Department(
        name=request.form['name'],
        floor=request.form.get('floor', ''),
        building_id=id
    )
    db.session.add(dept)
    db.session.commit()
    flash('Department added', 'success')
    return redirect(url_for('buildings.detail', id=id))


@buildings_bp.route('/department/<int:dept_id>/meter/add', methods=['POST'])
@login_required
def add_meter(dept_id):
    if not current_user.is_manager():
        flash('Access denied', 'danger')
        return redirect(url_for('buildings.index'))
    dept = Department.query.get_or_404(dept_id)
    meter = Meter(
        meter_id=request.form['meter_id'],
        name=request.form.get('name', ''),
        department_id=dept_id
    )
    db.session.add(meter)
    db.session.commit()
    flash('Meter added', 'success')
    return redirect(url_for('buildings.detail', id=dept.building_id))


@buildings_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_admin():
        flash('Access denied', 'danger')
        return redirect(url_for('buildings.index'))
    building = Building.query.get_or_404(id)
    db.session.delete(building)
    db.session.commit()
    flash('Building deleted', 'success')
    return redirect(url_for('buildings.index'))
