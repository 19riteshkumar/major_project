from flask import Blueprint, render_template, request
from flask_login import login_required
from models import Building, Department, Meter
from utils.energy_utils import predict_monthly_bill

billing_bp = Blueprint('billing', __name__, url_prefix='/billing')


@billing_bp.route('/')
@login_required
def index():
    buildings = Building.query.all()
    building_id = request.args.get('building_id', type=int)

    predictions = []
    building = None
    if building_id:
        building = Building.query.get(building_id)
        if building:
            for dept in building.departments:
                for meter in dept.meters:
                    pred = predict_monthly_bill(meter.id, building)
                    if pred:
                        pred['meter'] = meter.meter_id
                        pred['department'] = dept.name
                        predictions.append(pred)

    total_predicted_kwh = sum(p['predicted_kwh'] for p in predictions)
    total_predicted_cost = sum(p['predicted_cost'] for p in predictions)
    total_annual = sum(p['annual_estimate'] for p in predictions)

    return render_template('billing/index.html',
                           buildings=buildings,
                           building=building,
                           predictions=predictions,
                           total_kwh=round(total_predicted_kwh, 2),
                           total_cost=round(total_predicted_cost, 2),
                           total_annual=round(total_annual, 2),
                           selected_building=building_id)
