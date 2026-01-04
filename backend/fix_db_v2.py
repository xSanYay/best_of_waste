import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

async def fix_schema_v2():
    engine = create_async_engine(DATABASE_URL, isolation_level="AUTOCOMMIT")
    print(f"Connecting to {DATABASE_URL}")
    
    async with engine.connect() as conn:
        print("🔧 Starting Schema Migration V2...")

        # 1. Rename display_name -> name
        try:
            await conn.execute(text("ALTER TABLE users RENAME COLUMN display_name TO name"))
            print("✅ Renamed display_name -> name")
        except Exception as e:
            if "does not exist" in str(e):
                print("ℹ️ display_name column not found (already renamed?)")
            else:
                print(f"⚠️ Rename failed: {e}")

        # 2. Rename verified -> is_verified
        try:
            await conn.execute(text("ALTER TABLE users RENAME COLUMN verified TO is_verified"))
            print("✅ Renamed verified -> is_verified")
        except Exception as e:
             if "does not exist" in str(e):
                print("ℹ️ verified column not found (already renamed?)")
             else:
                print(f"⚠️ Rename failed: {e}")

        # 3. Add Missing Columns
        cols = [
            ("shop_name", "VARCHAR(200)"),
            ("address", "TEXT"),
            ("latitude", "FLOAT"),
            ("longitude", "FLOAT"),
            ("gst_number", "VARCHAR(20)"),
            ("trade_license", "VARCHAR(50)"),
            ("zabaan_score", "FLOAT DEFAULT 5.0"),
            ("total_weight_sold", "FLOAT DEFAULT 0.0"),
            ("total_revenue", "FLOAT DEFAULT 0.0"),
            ("carbon_credits", "FLOAT DEFAULT 0.0"),
            ("firebase_uid", "VARCHAR(128)"),
            ("language", "VARCHAR(10) DEFAULT 'en'"),
        ]
        
        for col_name, col_type in cols:
            try:
                await conn.execute(text(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {col_name} {col_type}"))
                print(f"✅ Add/Check column: {col_name}")
            except Exception as e:
                print(f"❌ Failed to add {col_name}: {e}")

        # 4. Handle Role (Enum vs Varchar)
        # Try to use enum, if fails, fallback/check
        try:
            # Check if userrole type exists, create if not
            await conn.execute(text("DO $$ BEGIN CREATE TYPE userrole AS ENUM ('seller', 'buyer', 'admin'); EXCEPTION WHEN duplicate_object THEN null; END $$;"))
            
            # Add role column
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS role userrole DEFAULT 'seller'"))
            print("✅ Added role column (enum)")
        except Exception as e:
            print(f"⚠️ Failed to add role enum: {e}")
            # Fallback to varchar
            try:
                 await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(20) DEFAULT 'seller'"))
                 print("✅ Added role column (varchar fallback)")
            except:
                pass
        
        # 5. Migrate is_admin -> role
        try:
            await conn.execute(text("UPDATE users SET role = 'admin'::userrole WHERE is_admin = TRUE"))
            print("✅ Migrated is_admin data")
        except Exception as e:
             print(f"ℹ️ Data migration note: {e}")

    await engine.dispose()
    print("✨ Migration V2 Complete")

if __name__ == "__main__":
    asyncio.run(fix_schema_v2())
