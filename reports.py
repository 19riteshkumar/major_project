from flask import Blueprint, render_template, request, send_file, flash, redirect, url_for
from flask_login import login_required
from models import Building
from utils.report_utils import generate_pdf_report, generate_excel_report
from datetime import datetime

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    return render_template('reports/index.html', buildings=buildings)


@reports_bp.route('/download/pdf')
@login_required
def download_pdf():
    building_id = request.args.get('building_id', type=int)
    month = request.args.get('month', type=int) or datetime.utcnow().month
    year = request.args.get('year', type=int) or datetime.utcnow().year

    if not building_id:
        flash('Select a building', 'warning')
        return redirect(url_for('reports.index'))

    buffer = generate_pdf_report(building_id, month, year)
    if not buffer:
        flash('Could not generate report', 'danger')
        return redirect(url_for('reports.index'))

    building = Building.query.get(building_id)
    filename = f"energy_report_{building.name}_{year}_{month:02d}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype='application/pdf')


@reports_bp.route('/download/excel')
@login_required
def download_excel():
    building_id = request.args.get('building_id', type=int)
    month = request.args.get('month', type=int) or datetime.utcnow().month
    year = request.args.get('year', type=int) or datetime.utcnow().year

    if not building_id:
        flash('Select a building', 'warning')
        return redirect(url_for('reports.index'))

    buffer = generate_excel_report(building_id, month, year)
    if not buffer:
        flash('Could not generate report', 'danger')
        return redirect(url_for('reports.index'))

    building = Building.query.get(building_id)
    filename = f"energy_report_{building.name}_{year}_{month:02d}.xlsx"
    return send_file(buffer, as_attachment=True, download_name=filename,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
