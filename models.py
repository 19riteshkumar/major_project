from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='viewer')  # admin, manager, viewer
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'

    def is_manager(self):
        return self.role in ('admin', 'manager')


class Building(db.Model):
    __tablename__ = 'buildings'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200))
    building_type = db.Column(db.String(50))  # office, campus, factory, home
    tariff_rate = db.Column(db.Float, default=0.12)  # cost per kWh
    peak_tariff_rate = db.Column(db.Float, default=0.20)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    departments = db.relationship('Department', backref='building', lazy=True, cascade='all, delete-orphan')


class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    floor = db.Column(db.String(20))
    building_id = db.Column(db.Integer, db.ForeignKey('buildings.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    meters = db.relationship('Meter', backref='department', lazy=True, cascade='all, delete-orphan')


class Meter(db.Model):
    __tablename__ = 'meters'
    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    installed_date = db.Column(db.DateTime, default=datetime.utcnow)
    readings = db.relationship('EnergyReading', backref='meter', lazy=True, cascade='all, delete-orphan')


class EnergyReading(db.Model):
    __tablename__ = 'energy_readings'
    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.Integer, db.ForeignKey('meters.id'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    kwh = db.Column(db.Float, nullable=False)
    voltage = db.Column(db.Float)
    current = db.Column(db.Float)
    power_factor = db.Column(db.Float, default=0.95)
    cost = db.Column(db.Float)
    is_peak_hour = db.Column(db.Boolean, default=False)

    __table_args__ = (db.Index('idx_meter_timestamp', 'meter_id', 'timestamp'),)


class Anomaly(db.Model):
    __tablename__ = 'anomalies'
    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.Integer, db.ForeignKey('meters.id'), nullable=False)
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
    anomaly_type = db.Column(db.String(50))  # spike, overnight, pattern
    description = db.Column(db.Text)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high
    reading_value = db.Column(db.Float)
    threshold_value = db.Column(db.Float)
    resolved = db.Column(db.Boolean, default=False)
    meter_ref = db.relationship('Meter', backref='anomalies')
