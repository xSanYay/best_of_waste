from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from typing import Optional

from database import get_db
from models import User, ScrapListing, MandiPrice, MaterialType, UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
async def get_admin_dashboard(db: AsyncSession = Depends(get_db)):
    """
    Get admin dashboard statistics
    """
    # Total users
    total_users = await db.scalar(select(func.count(User.id)))
    total_sellers = await db.scalar(select(func.count(User.id)).where(User.role == UserRole.SELLER))
    total_buyers = await db.scalar(select(func.count(User.id)).where(User.role == UserRole.BUYER))
    
    # Listings stats
    total_listings = await db.scalar(select(func.count(ScrapListing.id)))
    active_listings = await db.scalar(select(func.count(ScrapListing.id)).where(ScrapListing.is_active == True))
    flagged_listings = await db.scalar(select(func.count(ScrapListing.id)).where(ScrapListing.is_flagged == True))
    
    # Volume stats
    total_weight = await db.scalar(select(func.sum(ScrapListing.weight_kg)).where(ScrapListing.is_sold == True)) or 0
    total_carbon = await db.scalar(select(func.sum(ScrapListing.carbon_footprint_kg)).where(ScrapListing.is_sold == True)) or 0
    
    return {
        "users": {
            "total": total_users,
            "sellers": total_sellers,
            "buyers": total_buyers
        },
        "listings": {
            "total": total_listings,
            "active": active_listings,
            "flagged": flagged_listings
        },
        "impact": {
            "total_weight_kg": round(total_weight, 2),
            "total_carbon_saved_kg": round(total_carbon, 2)
        }
    }


@router.get("/flagged-listings")
async def get_flagged_listings(db: AsyncSession = Depends(get_db)):
    """
    Get all AI-flagged suspicious listings for review
    """
    result = await db.execute(
        select(ScrapListing)
        .where(ScrapListing.is_flagged == True)
        .order_by(ScrapListing.created_at.desc())
    )
    listings = result.scalars().all()
    
    return [
        {
            "id": l.id,
            "seller_id": l.seller_id,
            "material_name": l.material_name,
            "weight_kg": l.weight_kg,
            "flag_reason": l.flag_reason,
            "ai_confidence": l.ai_confidence,
            "image_url": l.image_url,
            "created_at": l.created_at
        }
        for l in listings
    ]


@router.post("/flagged-listings/{listing_id}/review")
async def review_flagged_listing(
    listing_id: int,
    approve: bool,
    db: AsyncSession = Depends(get_db)
):
    """
    Review and approve/reject a flagged listing
    """
    result = await db.execute(select(ScrapListing).where(ScrapListing.id == listing_id))
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    if approve:
        listing.is_flagged = False
        listing.flag_reason = None
    else:
        listing.is_active = False
    
    await db.commit()
    
    return {"message": "Listing reviewed", "approved": approve}


@router.get("/mandi-prices")
async def get_mandi_prices(db: AsyncSession = Depends(get_db)):
    """
    Get current mandi prices for all materials
    """
    from services.carbon_engine import carbon_engine
    return carbon_engine.prices


@router.post("/mandi-prices")
async def update_mandi_price(
    material_type: str,
    price_per_kg: float,
    admin_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Update mandi price for a material
    """
    # Verify admin
    result = await db.execute(select(User).where(User.id == admin_id))
    admin = result.scalar_one_or_none()
    
    if not admin or admin.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Save to database
    mandi_price = MandiPrice(
        material_type=MaterialType(material_type),
        price_per_kg=price_per_kg,
        set_by=admin_id
    )
    db.add(mandi_price)
    await db.commit()
    
    # Update runtime prices
    from services.carbon_engine import carbon_engine
    carbon_engine.update_mandi_price(material_type, price_per_kg)
    
    return {"message": "Price updated", "material": material_type, "price": price_per_kg}


@router.get("/verification-queue")
async def get_verification_queue(db: AsyncSession = Depends(get_db)):
    """
    Get sellers pending verification (high value or with GST)
    """
    result = await db.execute(
        select(User)
        .where(
            User.role == UserRole.SELLER,
            User.is_verified == False,
            (User.gst_number != None) | (User.total_revenue >= 50000)
        )
        .order_by(User.total_revenue.desc())
    )
    users = result.scalars().all()
    
    return [
        {
            "id": u.id,
            "name": u.name,
            "shop_name": u.shop_name,
            "phone": u.phone,
            "gst_number": u.gst_number,
            "trade_license": u.trade_license,
            "total_revenue": u.total_revenue,
            "zabaan_score": u.zabaan_score,
            "created_at": u.created_at
        }
        for u in users
    ]


@router.post("/verify-seller/{user_id}")
async def verify_seller(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Verify a seller
    """
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_verified = True
    user.zabaan_score = min(10, user.zabaan_score + 1)  # Boost score on verification
    await db.commit()
    
    return {"message": "Seller verified", "user_id": user_id}
