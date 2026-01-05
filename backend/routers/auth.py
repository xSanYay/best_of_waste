from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import os

from database import get_db
from models import User, Language
from schemas import OTPVerifyRequest, UserCreate, UserResponse, LanguageUpdate, UserProfileUpdate

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Firebase Admin SDK (optional - works without it for demo)
firebase_app = None
try:
    import firebase_admin
    from firebase_admin import credentials, auth as firebase_auth
    
    cred_path = os.getenv("FIREBASE_CREDENTIALS")
    if cred_path and os.path.exists(cred_path):
        cred = credentials.Certificate(cred_path)
        firebase_app = firebase_admin.initialize_app(cred)
except Exception as e:
    print(f"Firebase not configured: {e}")


@router.post("/verify-otp", response_model=UserResponse)
async def verify_otp_and_login(
    request: OTPVerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify Firebase OTP token and create/login user
    """
    firebase_uid = None
    
    # Verify Firebase token if available
    if firebase_app:
        try:
            decoded_token = firebase_auth.verify_id_token(request.firebase_token)
            firebase_uid = decoded_token['uid']
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Invalid Firebase token: {e}")
    else:
        # Demo mode - accept any token
        firebase_uid = f"demo_{request.phone}"
    
    # Check if user exists
    result = await db.execute(select(User).where(User.phone == request.phone))
    user = result.scalar_one_or_none()
    
    if not user:
        # Create new user
        user = User(
            phone=request.phone,
            firebase_uid=firebase_uid,
            language=Language.HINDI
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    return user


@router.post("/register", response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user with full details
    """
    # Check if phone already registered
    result = await db.execute(select(User).where(User.phone == user_data.phone))
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(status_code=400, detail="Phone already registered")
    
    user = User(
        phone=user_data.phone,
        name=user_data.name,
        role=user_data.role,
        language=user_data.language,
        shop_name=user_data.shop_name,
        address=user_data.address,
        latitude=user_data.latitude,
        longitude=user_data.longitude
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user


@router.put("/language")
async def update_language(
    update: LanguageUpdate,
    user_id: str,  # In production, get from JWT token
    db: AsyncSession = Depends(get_db)
):
    """
    Update user's preferred language
    """
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.language = update.language
    await db.commit()
    
    return {"message": "Language updated", "language": update.language}


@router.get("/user/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get user profile
    """
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.put("/profile/{user_id}", response_model=UserResponse)
async def update_profile(
    user_id: str,
    profile: UserProfileUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update user profile (Name, Role, details)
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid User ID format")

    result = await db.execute(select(User).where(User.id == user_uuid))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.name = profile.name
    user.role = profile.role.value
    if profile.language:
        user.language = profile.language.value
    if profile.shop_name:
        user.shop_name = profile.shop_name
    if profile.address:
        user.address = profile.address
        
    await db.commit()
    await db.refresh(user)
    
    return user

@router.get("/firebase-config")
async def get_firebase_config():
    """
    Get Firebase Client Configuration from Environment Variables
    """
    return {
        "apiKey": os.getenv("FIREBASE_API_KEY"),
        "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN"),
        "projectId": os.getenv("FIREBASE_PROJECT_ID"),
        "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET"),
        "messagingSenderId": os.getenv("FIREBASE_MESSAGING_SENDER_ID"),
        "appId": os.getenv("FIREBASE_APP_ID"),
        "measurementId": os.getenv("FIREBASE_MEASUREMENT_ID")
    }
