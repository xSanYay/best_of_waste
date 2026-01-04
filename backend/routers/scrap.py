from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import os
import uuid
from uuid import UUID
import aiofiles

from database import get_db
from models import ScrapListing, User, MaterialType
from schemas import ScrapAnalysisResponse, ListingCreate, ListingResponse, ListingSearch
from services.gemini_service import gemini_service
from services.carbon_engine import carbon_engine

router = APIRouter(prefix="/scrap", tags=["Scrap Analysis"])

# Upload directory
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze", response_model=ScrapAnalysisResponse)
async def analyze_scrap(
    image: UploadFile = File(...),
    weight_kg: float = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None)
):
    """
    Analyze a scrap image using Gemini AI
    Returns material type, quality grade, price, and carbon impact
    """
    # Read image
    image_data = await image.read()
    
    # Analyze with Gemini
    analysis = await gemini_service.analyze_scrap_image(image_data)
    
    # Get material type
    material_type = analysis.get("material_type", "mixed")
    quality_grade = analysis.get("quality_grade", 5)
    
    # Calculate carbon impact
    impact = carbon_engine.calculate_impact(material_type, weight_kg, quality_grade)
    
    # Calculate price
    price_per_kg = carbon_engine.get_price(material_type, 1, quality_grade)
    total_price = carbon_engine.get_price(material_type, weight_kg, quality_grade)
    
    return ScrapAnalysisResponse(
        material_type=MaterialType(material_type),
        material_name=analysis.get("material_name", "Unknown"),
        quality_grade=quality_grade,
        ai_confidence=analysis.get("confidence", 0.7),
        price_per_kg=price_per_kg,
        total_price=total_price,
        carbon_footprint_kg=impact.carbon_kg,
        water_saved_liters=impact.water_liters,
        trees_equivalent=impact.trees,
        energy_saved_kwh=impact.energy_kwh,
        impact_summary=impact.summary
    )


@router.post("/listing", response_model=ListingResponse)
async def create_listing(
    image: UploadFile = File(...),
    weight_kg: float = Form(...),
    seller_id: str = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new scrap listing after AI analysis
    """
    # Read and save image
    image_data = await image.read()
    filename = f"{uuid.uuid4().hex}_{image.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    async with aiofiles.open(filepath, 'wb') as f:
        await f.write(image_data)
    
    # Analyze with Gemini
    analysis = await gemini_service.analyze_scrap_image(image_data)
    
    material_type = analysis.get("material_type", "mixed")
    quality_grade = analysis.get("quality_grade", 5)
    
    # Calculate impact and price
    impact = carbon_engine.calculate_impact(material_type, weight_kg, quality_grade)
    price_per_kg = carbon_engine.get_price(material_type, 1, quality_grade)
    total_price = carbon_engine.get_price(material_type, weight_kg, quality_grade)
    
    # Create listing
    listing = ScrapListing(
        seller_id=UUID(seller_id),
        material_type=MaterialType(material_type),
        material_name=analysis.get("material_name", "Unknown"),
        quality_grade=quality_grade,
        weight_kg=weight_kg,
        price_per_kg=price_per_kg,
        total_price=total_price,
        image_path=filepath,
        image_url=f"/uploads/{filename}",
        latitude=latitude,
        longitude=longitude,
        location_verified=latitude is not None and longitude is not None,
        carbon_footprint_kg=impact.carbon_kg,
        water_saved_liters=impact.water_liters,
        trees_equivalent=impact.trees,
        energy_saved_kwh=impact.energy_kwh,
        ai_confidence=analysis.get("confidence", 0.7),
        ai_analysis=str(analysis),
        is_flagged=analysis.get("is_suspicious", False),
        flag_reason=analysis.get("suspicion_reason")
    )
    
    db.add(listing)
    await db.commit()
    await db.refresh(listing)
    
    return listing


@router.get("/listings", response_model=list[ListingResponse])
async def get_listings(
    seller_id: Optional[str] = None,
    material_type: Optional[str] = None,
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """
    Get scrap listings with optional filters
    """
    query = select(ScrapListing)
    
    if seller_id:
        query = query.where(ScrapListing.seller_id == UUID(seller_id))
    if material_type:
        query = query.where(ScrapListing.material_type == material_type)
    if active_only:
        query = query.where(ScrapListing.is_active == True)
    
    query = query.order_by(ScrapListing.created_at.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/listing/{listing_id}", response_model=ListingResponse)
async def get_listing(listing_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get a specific listing by ID
    """
    result = await db.execute(select(ScrapListing).where(ScrapListing.id == UUID(listing_id)))
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    return listing


@router.post("/search", response_model=list[ListingResponse])
async def search_nearby_listings(
    search: ListingSearch,
    db: AsyncSession = Depends(get_db)
):
    """
    Search for listings within a radius
    Uses simple bounding box for now (can upgrade to PostGIS later)
    """
    # Approximate km to degrees (varies by latitude)
    km_per_degree = 111.0
    lat_range = search.radius_km / km_per_degree
    lon_range = search.radius_km / (km_per_degree * 0.85)  # Adjust for longitude
    
    query = select(ScrapListing).where(
        ScrapListing.is_active == True,
        ScrapListing.is_sold == False,
        ScrapListing.latitude.between(search.latitude - lat_range, search.latitude + lat_range),
        ScrapListing.longitude.between(search.longitude - lon_range, search.longitude + lon_range)
    )
    
    if search.material_type:
        query = query.where(ScrapListing.material_type == search.material_type)
    if search.min_quality:
        query = query.where(ScrapListing.quality_grade >= search.min_quality)
    
    result = await db.execute(query)
    return result.scalars().all()
