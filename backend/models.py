from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum
import uuid

class UserRole(str, enum.Enum):
    SELLER = "seller"
    BUYER = "buyer"
    ADMIN = "admin"

class Language(str, enum.Enum):
    KANNADA = "kn"
    HINDI = "hi"
    TAMIL = "ta"
    MALAYALAM = "ml"
    MARATHI = "mr"
    TELUGU = "te"
    ENGLISH = "en"

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    phone = Column(String(15), unique=True, index=True, nullable=False)
    name = Column(String(100))
    role = Column(String(20), default="seller")
    language = Column(String(10), default="hi")
    firebase_uid = Column(String(128), unique=True)
    
    # Seller specific
    shop_name = Column(String(200))
    address = Column(Text)
    latitude = Column(Float)
    longitude = Column(Float)
    gst_number = Column(String(20))
    trade_license = Column(String(50))
    is_verified = Column(Boolean, default=False)
    
    # Reputation
    zabaan_score = Column(Float, default=5.0)
    total_weight_sold = Column(Float, default=0.0)
    total_revenue = Column(Float, default=0.0)
    carbon_credits = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    listings = relationship("ScrapListing", back_populates="seller")
    purchases = relationship("Transaction", back_populates="buyer", foreign_keys="Transaction.buyer_id")
    sales = relationship("Transaction", back_populates="seller", foreign_keys="Transaction.seller_id")

class MaterialType(str, enum.Enum):
    PAPER = "paper"
    CARDBOARD = "cardboard"
    PLASTIC_PET = "plastic_pet"
    PLASTIC_HDPE = "plastic_hdpe"
    PLASTIC_MIXED = "plastic_mixed"
    IRON = "iron"
    STEEL = "steel"
    ALUMINIUM = "aluminium"
    COPPER = "copper"
    BRASS = "brass"
    GLASS = "glass"
    E_WASTE = "e_waste"
    MIXED = "mixed"

class ScrapListing(Base):
    __tablename__ = "scrap_listings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    seller_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Material details
    material_type = Column(Enum(MaterialType), nullable=False)
    material_name = Column(String(100))
    quality_grade = Column(Float)
    weight_kg = Column(Float)
    
    # Pricing
    price_per_kg = Column(Float)
    total_price = Column(Float)
    
    # Media
    image_url = Column(String(500))
    image_path = Column(String(500))
    
    # Geolocation
    latitude = Column(Float)
    longitude = Column(Float)
    location_verified = Column(Boolean, default=False)
    
    # Carbon impact
    carbon_footprint_kg = Column(Float)
    water_saved_liters = Column(Float)
    trees_equivalent = Column(Float)
    energy_saved_kwh = Column(Float)
    
    # AI analysis
    ai_confidence = Column(Float)
    ai_analysis = Column(Text)
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(String(200))
    
    # Status
    is_active = Column(Boolean, default=True)
    is_sold = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    seller = relationship("User", back_populates="listings")
    transaction = relationship("Transaction", back_populates="listing", uselist=False)

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    listing_id = Column(UUID(as_uuid=True), ForeignKey("scrap_listings.id"), nullable=False)
    seller_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    buyer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Transaction details
    final_price = Column(Float, nullable=False)
    weight_confirmed = Column(Float)
    
    # Carbon transfer
    carbon_credits_transferred = Column(Float)
    
    # Certificate
    certificate_id = Column(String(50), unique=True)
    certificate_url = Column(String(500))
    
    # Status
    status = Column(String(20), default="pending")
    pickup_date = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    listing = relationship("ScrapListing", back_populates="transaction")
    buyer = relationship("User", back_populates="purchases", foreign_keys=[buyer_id])
    seller = relationship("User", back_populates="sales", foreign_keys=[seller_id])

class MandiPrice(Base):
    __tablename__ = "mandi_prices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    material_type = Column(Enum(MaterialType), nullable=False)
    price_per_kg = Column(Float, nullable=False)
    date = Column(DateTime(timezone=True), server_default=func.now())
    set_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
