from app.core.database import Base
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship

class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(Text, nullable=True)
    capacity = Column(Integer, default=0)
    image_url = Column(String(500), nullable=True)

    sectors = relationship("Sector", back_populates="venue")
    events = relationship("Event", back_populates="venue")
