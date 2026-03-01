from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
from .database import Base


class Ward(Base):
    __tablename__ = "wards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    zone = Column(String, nullable=False)
    drainage_capacity = Column(Float, nullable=False)  # mm/hr
    soil_type = Column(String, nullable=False)
    maintenance_index = Column(Float, nullable=False)  # 0.0 to 1.0
    geom = Column(Geometry('MULTIPOLYGON', srid=4326))

    # Relationship to hotspots
    hotspots = relationship("Hotspot", back_populates="ward")
    weather_logs = relationship("WeatherLog", back_populates="ward")


class Hotspot(Base):
    __tablename__ = "micro_hotspots"

    id = Column(Integer, primary_key=True, index=True)
    ward_id = Column(Integer, ForeignKey("wards.id"), nullable=False)
    elevation = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # e.g., High, Medium, Low
    geom = Column(Geometry('POINT', srid=4326))

    # Relationship to ward
    ward = relationship("Ward", back_populates="hotspots")


class WeatherLog(Base):
    __tablename__ = "weather_logs"

    id = Column(Integer, primary_key=True, index=True)
    ward_id = Column(Integer, ForeignKey("wards.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    rainfall_mm = Column(Float, nullable=False)
    alert_status = Column(String, nullable=False)  # Red/Yellow/Green

    # Relationship to ward
    ward = relationship("Ward", back_populates="weather_logs")