from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os

from database import get_db
from models import Transaction, ScrapListing, User
from schemas import CertificateRequest, CertificateResponse, CarbonImpact
from services.carbon_engine import carbon_engine
from services.certificate_generator import certificate_generator

router = APIRouter(prefix="/carbon", tags=["Carbon & Certificates"])


@router.post("/calculate", response_model=CarbonImpact)
async def calculate_carbon_impact(
    material_type: str,
    weight_kg: float,
    quality_grade: int = 5
):
    """
    Calculate carbon impact for a material
    """
    impact = carbon_engine.calculate_impact(material_type, weight_kg, quality_grade)
    
    return CarbonImpact(
        carbon_kg=impact.carbon_kg,
        water_liters=impact.water_liters,
        trees=impact.trees,
        energy_kwh=impact.energy_kwh,
        summary=impact.summary
    )


@router.post("/certificate/generate")
async def generate_certificate(
    listing_id: int,
    buyer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a Green Trust Certificate for a completed transaction
    """
    # Get listing
    result = await db.execute(select(ScrapListing).where(ScrapListing.id == listing_id))
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    # Get seller
    result = await db.execute(select(User).where(User.id == listing.seller_id))
    seller = result.scalar_one_or_none()
    
    # Get buyer
    result = await db.execute(select(User).where(User.id == buyer_id))
    buyer = result.scalar_one_or_none()
    
    if not seller or not buyer:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate certificate ID
    cert_id = certificate_generator.generate_certificate_id()
    
    # Read scrap image if exists
    scrap_image = None
    if listing.image_path and os.path.exists(listing.image_path):
        with open(listing.image_path, 'rb') as f:
            scrap_image = f.read()
    
    # Generate certificate
    cert_bytes, cert_path = certificate_generator.generate_certificate(
        certificate_id=cert_id,
        seller_name=seller.name or seller.shop_name or "Green Warrior",
        buyer_name=buyer.name or buyer.shop_name or "Eco Partner",
        material_name=listing.material_name,
        weight_kg=listing.weight_kg,
        carbon_saved_kg=listing.carbon_footprint_kg,
        water_saved_liters=listing.water_saved_liters,
        trees_equivalent=listing.trees_equivalent,
        energy_saved_kwh=listing.energy_saved_kwh,
        scrap_image=scrap_image,
        latitude=listing.latitude,
        longitude=listing.longitude
    )
    
    # Create transaction record
    transaction = Transaction(
        listing_id=listing_id,
        seller_id=listing.seller_id,
        buyer_id=buyer_id,
        final_price=listing.total_price,
        weight_confirmed=listing.weight_kg,
        carbon_credits_transferred=listing.carbon_footprint_kg,
        certificate_id=cert_id,
        certificate_url=f"/carbon/certificate/{cert_id}",
        status="completed"
    )
    
    db.add(transaction)
    
    # Update listing as sold
    listing.is_sold = True
    listing.is_active = False
    
    # Update seller stats
    seller.total_weight_sold += listing.weight_kg
    seller.total_revenue += listing.total_price
    seller.carbon_credits += listing.carbon_footprint_kg
    
    await db.commit()
    
    return {
        "certificate_id": cert_id,
        "certificate_url": f"/carbon/certificate/{cert_id}",
        "certificate_download": f"/carbon/certificate/{cert_id}/download",
        "seller_name": seller.name or seller.shop_name,
        "buyer_name": buyer.name or buyer.shop_name,
        "material": listing.material_name,
        "weight_kg": listing.weight_kg,
        "carbon_saved_kg": listing.carbon_footprint_kg,
        "impact_summary": carbon_engine.calculate_impact(
            listing.material_type.value, 
            listing.weight_kg, 
            listing.quality_grade
        ).summary
    }


@router.get("/certificate/{certificate_id}/download")
async def download_certificate(certificate_id: str):
    """
    Download the certificate image
    """
    cert_path = os.path.join(
        os.path.dirname(__file__), "..", "..", 
        "certificates", f"certificate_{certificate_id}.png"
    )
    
    if not os.path.exists(cert_path):
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    return FileResponse(
        cert_path,
        media_type="image/png",
        filename=f"green_trust_certificate_{certificate_id}.png"
    )


@router.get("/user/{user_id}/impact")
async def get_user_carbon_impact(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get cumulative carbon impact for a user
    """
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all completed transactions for this user (as seller)
    result = await db.execute(
        select(ScrapListing).where(
            ScrapListing.seller_id == user_id,
            ScrapListing.is_sold == True
        )
    )
    listings = result.scalars().all()
    
    total_carbon = sum(l.carbon_footprint_kg or 0 for l in listings)
    total_water = sum(l.water_saved_liters or 0 for l in listings)
    total_trees = sum(l.trees_equivalent or 0 for l in listings)
    total_energy = sum(l.energy_saved_kwh or 0 for l in listings)
    
    return {
        "user_id": user_id,
        "total_weight_sold": user.total_weight_sold,
        "total_carbon_saved_kg": total_carbon,
        "total_water_saved_liters": total_water,
        "total_trees_equivalent": total_trees,
        "total_energy_saved_kwh": total_energy,
        "carbon_credits": user.carbon_credits,
        "impact_summary": carbon_engine._generate_summary(
            total_carbon, total_water, total_trees, total_energy
        )
    }
