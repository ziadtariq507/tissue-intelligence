"""
Tissue Intelligence Platform - Database Models
SQLite persistence for historical market data, users, competitors, opportunities
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = "sqlite:///./tissue_intelligence.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="employee")  # admin or employee
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

class PulpPrice(Base):
    __tablename__ = "pulp_prices"
    id = Column(Integer, primary_key=True, index=True)
    grade = Column(String, index=True)  # BHKP, BEK, NBSK, etc.
    market = Column(String, index=True)
    price_usd = Column(Float)
    price_eur = Column(Float, nullable=True)
    currency_unit = Column(String, default="USD/metric tonne")
    quote_date = Column(DateTime)
    source = Column(String)
    source_url = Column(String, nullable=True)
    is_spot = Column(Boolean, default=True)
    notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)

class EnergyPrice(Base):
    __tablename__ = "energy_prices"
    id = Column(Integer, primary_key=True, index=True)
    product = Column(String, index=True)  # Brent, TTF, UK NBP, Electricity, etc.
    market = Column(String)
    price = Column(Float)
    unit = Column(String)
    quote_date = Column(DateTime)
    source = Column(String)
    source_url = Column(String, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)

class ShippingRate(Base):
    __tablename__ = "shipping_rates"
    id = Column(Integer, primary_key=True, index=True)
    route = Column(String, index=True)
    container_type = Column(String)  # 20ft, 40ft, 40HC
    rate_usd = Column(Float)
    rate_gbp = Column(Float, nullable=True)
    transit_days = Column(Integer, nullable=True)
    shipping_line = Column(String, nullable=True)
    validity = Column(String, nullable=True)
    quote_date = Column(DateTime)
    source = Column(String)
    recorded_at = Column(DateTime, default=datetime.utcnow)

class Competitor(Base):
    __tablename__ = "competitors"
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    country = Column(String)
    products = Column(Text)  # JSON or comma-separated
    factory_locations = Column(Text)
    capacity_notes = Column(Text)
    latest_developments = Column(Text)
    sources = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow)

class Opportunity(Base):
    __tablename__ = "opportunities"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    type = Column(String)  # customer, distributor, private-label, tender
    company = Column(String, nullable=True)
    country = Column(String)
    description = Column(Text)
    status = Column(String, default="new")  # new, contacted, in-progress, won, lost
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class DailyReport(Base):
    __tablename__ = "daily_reports"
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String, index=True)  # pulp, energy, tissue, ceo, shipping
    report_date = Column(DateTime)
    content = Column(Text)
    executive_summary = Column(Text, nullable=True)
    sources = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String)  # pulp_change, energy, shipping, competitor, opportunity
    severity = Column(String)  # info, warning, critical
    title = Column(String)
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    related_data = Column(JSON, nullable=True)

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String, nullable=True)

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")

if __name__ == "__main__":
    init_db()