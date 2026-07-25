from app.core.database import Base
from sqlalchemy import Column, Integer, String, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

class SectorType(str, enum.Enum):
    VIP = "VIP"
    KAT1 = "KAT1"
    KAT2 = "KAT2"
    BALKON = "BALKON"
    GENEL = "GENEL"

class Sector(Base):
    __tablename__ = "sectors"

    id = Column(Integer, primary_key=True, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False)
    name = Column(String(100), nullable=False)
    sector_type = Column(Enum(SectorType), default=SectorType.GENEL)
    row_count = Column(Integer, default=10)
    seat_per_row = Column(Integer, default=10)
    color_code = Column(String(20), default="#4CAF50")

    venue = relationship("Venue", back_populates="sectors")
    seats = relationship("Seat", back_populates="sector")
    event_sectors = relationship("EventSector", back_populates="sector")
