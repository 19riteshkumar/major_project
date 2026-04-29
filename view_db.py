"""
Quick database viewer script
Run: python view_db.py
"""
from app import create_app
from models import User, Building, Department, Meter, EnergyReading, Anomaly
from extensions import db

app = create_app()

with app.app_context():
    print("=" * 60)
    print("ENERGY MONITORING DATABASE - DATA VIEWER")
    print("=" * 60)
    
    # Users
    print("\n📊 USERS:")
    print("-" * 60)
    users = User.query.all()
    for user in users:
        print(f"  ID: {user.id} | Username: {user.username} | Email: {user.email} | Role: {user.role}")
    
    # Buildings
    print("\n🏢 BUILDINGS:")
    print("-" * 60)
    buildings = Building.query.all()
    for building in buildings:
        print(f"  ID: {building.id} | Name: {building.name} | Type: {building.building_type} | Tariff: ₹{building.tariff_rate}/kWh")
    
    # Departments
    print("\n🏛️ DEPARTMENTS:")
    print("-" * 60)
    departments = Department.query.all()
    for dept in departments:
        print(f"  ID: {dept.id} | Name: {dept.name} | Floor: {dept.floor} | Building: {dept.building.name}")
    
    # Meters
    print("\n📈 METERS:")
    print("-" * 60)
    meters = Meter.query.all()
    for meter in meters:
        print(f"  ID: {meter.id} | Meter ID: {meter.meter_id} | Name: {meter.name} | Department: {meter.department.name}")
    
    # Energy Readings (last 10)
    print("\n⚡ ENERGY READINGS (Last 10):")
    print("-" * 60)
    readings = EnergyReading.query.order_by(EnergyReading.timestamp.desc()).limit(10).all()
    for reading in readings:
        print(f"  Meter: {reading.meter.meter_id} | kWh: {reading.kwh} | Cost: ₹{reading.cost if reading.cost else 0:.2f} | Time: {reading.timestamp}")
    
    # Anomalies
    print("\n⚠️  ANOMALIES:")
    print("-" * 60)
    anomalies = Anomaly.query.all()
    for anomaly in anomalies:
        status = "Resolved" if anomaly.resolved else "Pending"
        print(f"  Type: {anomaly.anomaly_type} | Severity: {anomaly.severity} | Status: {status} | Description: {anomaly.description}")
    
    print("\n" + "=" * 60)
    print(f"Total Records:")
    print(f"  Users: {User.query.count()}")
    print(f"  Buildings: {Building.query.count()}")
    print(f"  Departments: {Department.query.count()}")
    print(f"  Meters: {Meter.query.count()}")
    print(f"  Energy Readings: {EnergyReading.query.count()}")
    print(f"  Anomalies: {Anomaly.query.count()}")
    print("=" * 60)
