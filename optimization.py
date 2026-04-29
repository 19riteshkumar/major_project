from flask import Blueprint, render_template, request
from flask_login import login_required
from models import Building, Department, Meter
from utils.energy_utils import get_optimization_recommendations

optimization_bp = Blueprint('optimization', __name__, url_prefix='/optimization')


@optimization_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    building_id = request.args.get('building_id', type=int)

    recommendations = []
    building = None
    total_savings = 0

    if building_id:
        building = Building.query.get(building_id)
        if building:
            for dept in building.departments:
                for meter in dept.meters:
                    recs = get_optimization_recommendations(meter.id, building)
                    for r in recs:
                        r['meter'] = meter.meter_id
                        r['department'] = dept.name
                    recommendations.extend(recs)
            total_savings = sum(r['savings'] for r in recommendations)

    return render_template('optimization/index.html',
                           buildings=buildings,
                           building=building,
                           recommendations=recommendations,
                           total_savings=round(total_savings, 2),
                           selected_building=building_id)
