import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

async def fix_updated_at():
    engine = create_async_engine(DATABASE_URL, isolation_level="AUTOCOMMIT")
    print(f"Connecting to {DATABASE_URL}")
    
    async with engine.connect() as conn:
        print("🔧 Adding updated_at column...")
        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE"))
            print("✅ Added updated_at column")
        except Exception as e:
            print(f"❌ Failed to add updated_at: {e}")

    await engine.dispose()
    print("✨ Fix Complete")

if __name__ == "__main__":
    asyncio.run(fix_updated_at())
