import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

async def fix_schema():
    engine = create_async_engine(DATABASE_URL)
    
    async with engine.begin() as conn:
        print("🔧 Checking and fixing schema...")
        
        # 1. Check if 'name' column exists in 'users'
        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN name VARCHAR(100)"))
            print("✅ Added 'name' column to users table")
        except Exception as e:
            if "already exists" in str(e):
                print("ℹ️ 'name' column already exists")
            else:
                print(f"⚠️ Error adding name column: {e}")

        # 2. Check other likely missing columns based on models.py
        columns_to_add = [
            ("shop_name", "VARCHAR(200)"),
            ("address", "TEXT"),
            ("latitude", "FLOAT"),
            ("longitude", "FLOAT"),
            ("gst_number", "VARCHAR(20)"),
            ("trade_license", "VARCHAR(50)"),
            ("is_verified", "BOOLEAN DEFAULT FALSE"),
            ("zabaan_score", "FLOAT DEFAULT 5.0"),
            ("total_weight_sold", "FLOAT DEFAULT 0.0"),
            ("total_revenue", "FLOAT DEFAULT 0.0"),
            ("carbon_credits", "FLOAT DEFAULT 0.0"),
            ("firebase_uid", "VARCHAR(128)"),
            ("language", "VARCHAR(10)"),
            ("role", "VARCHAR(20)")
        ]

        for col, dtype in columns_to_add:
            try:
                await conn.execute(text(f"ALTER TABLE users ADD COLUMN {col} {dtype}"))
                print(f"✅ Added '{col}' column")
            except Exception as e:
                # Ignore if column already exists
                pass

    await engine.dispose()
    print("✨ Schema repair complete")

if __name__ == "__main__":
    asyncio.run(fix_schema())
