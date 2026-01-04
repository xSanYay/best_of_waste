from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
from uuid import UUID

# Enums
class UserRole(str, Enum):
    SELLER = "seller"
    BUYER = "buyer"
    ADMIN = "admin"

class Language(str, Enum):
    KANNADA = "kn"
    HINDI = "hi"
    TAMIL = "ta"
    MALAYALAM = "ml"
    MARATHI = "mr"
    TELUGU = "te"
    ENGLISH = "en"

class MaterialType(str, Enum):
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

# Auth Schemas
class OTPVerifyRequest(BaseModel):
    phone: str
    firebase_token: str

class UserCreate(BaseModel):
    phone: str
    name: str
    role: UserRole = UserRole.SELLER
    language: Language = Language.HINDI
    shop_name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class UserResponse(BaseModel):
    id: UUID
    phone: str
    name: Optional[str]
    role: UserRole
    language: Language
    shop_name: Optional[str]
    zabaan_score: float
    total_weight_sold: float
    total_revenue: float
    carbon_credits: float
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    name: str
    role: UserRole
    language: Optional[Language] = None
    shop_name: Optional[str] = None
    address: Optional[str] = None

class LanguageUpdate(BaseModel):
    language: Language

# Scrap Analysis Schemas
class ScrapAnalysisRequest(BaseModel):
    weight_kg: float = Field(..., gt=0)
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ScrapAnalysisResponse(BaseModel):
    material_type: MaterialType
    material_name: str
    quality_grade: int
    ai_confidence: float
    price_per_kg: float
    total_price: float
    carbon_footprint_kg: float
    water_saved_liters: float
    trees_equivalent: float
    energy_saved_kwh: float
    impact_summary: str

class ListingCreate(BaseModel):
    material_type: MaterialType
    material_name: str
    quality_grade: int
    weight_kg: float
    price_per_kg: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    ai_analysis: Optional[str] = None
    ai_confidence: Optional[float] = None

class ListingResponse(BaseModel):
    id: UUID
    seller_id: UUID
    material_type: MaterialType
    material_name: str
    quality_grade: int
    weight_kg: float
    price_per_kg: float
    total_price: float
    image_url: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    carbon_footprint_kg: float
    water_saved_liters: float
    trees_equivalent: float
    is_active: bool
    is_sold: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Carbon Schemas
class CarbonImpact(BaseModel):
    carbon_kg: float
    water_liters: float
    trees: float
    energy_kwh: float
    summary: str

# Certificate Schemas
class CertificateRequest(BaseModel):
    transaction_id: UUID

class CertificateResponse(BaseModel):
    certificate_id: str
    certificate_url: str
    seller_name: str
    buyer_name: str
    material: str
    weight_kg: float
    carbon_saved_kg: float
    impact_summary: str
    created_at: datetime

# Mandi Schemas
class MandiPriceUpdate(BaseModel):
    material_type: MaterialType
    price_per_kg: float

class MandiPriceResponse(BaseModel):
    material_type: MaterialType
    price_per_kg: float
    date: datetime

# Dashboard Schemas
class SellerDashboard(BaseModel):
    total_weight_sold: float
    total_revenue: float
    zabaan_score: float
    carbon_credits: float
    active_listings: int
    completed_transactions: int

class BuyerDashboard(BaseModel):
    total_weight_purchased: float
    total_spent: float
    carbon_claimed: float
    certificates_count: int

# Search Schemas
class ListingSearch(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 10
    material_type: Optional[MaterialType] = None
    min_quality: Optional[int] = None
