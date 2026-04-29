import os
from flask import Flask
from config import Config
from extensions import db, login_manager
from models import User, Building, Department, Meter


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    os.makedirs(app.config.get('REPORT_FOLDER', 'reports'), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.buildings import buildings_bp
    from routes.energy import energy_bp
    from routes.anomaly import anomaly_bp
    from routes.billing import billing_bp
    from routes.optimization import optimization_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(buildings_bp)
    app.register_blueprint(energy_bp)
    app.register_blueprint(anomaly_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(optimization_bp)
    app.register_blueprint(reports_bp)

    with app.app_context():
        db.create_all()
        _seed_admin(app)

    return app


def _seed_admin(app):
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@energy.local', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)

        manager = User(username='manager', email='manager@energy.local', role='manager')
        manager.set_password('manager123')
        db.session.add(manager)

        viewer = User(username='viewer', email='viewer@energy.local', role='viewer')
        viewer.set_password('viewer123')
        db.session.add(viewer)

        # Seed demo building
        b = Building(name='Main Office', address='123 Energy St', building_type='office',
                     tariff_rate=0.12, peak_tariff_rate=0.20)
        db.session.add(b)
        db.session.flush()

        depts = [
            Department(name='IT Department', floor='1st', building_id=b.id),
            Department(name='HR Department', floor='2nd', building_id=b.id),
            Department(name='Operations', floor='3rd', building_id=b.id),
        ]
        db.session.add_all(depts)
        db.session.flush()

        meters = [
            Meter(meter_id='MTR-001', name='IT Main Meter', department_id=depts[0].id),
            Meter(meter_id='MTR-002', name='HR Main Meter', department_id=depts[1].id),
            Meter(meter_id='MTR-003', name='Ops Main Meter', department_id=depts[2].id),
        ]
        db.session.add_all(meters)
        db.session.commit()


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
