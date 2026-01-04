import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

async def check_schema():
    print(f"Connecting to: {DATABASE_URL}")
    engine = create_async_engine(DATABASE_URL)
    
    async with engine.connect() as conn:
        result = await conn.execute(text(
            "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'users'"
        ))
        rows = result.fetchall()
        print("\nColumns in 'users' table:")
        found_name = False
        for row in rows:
            print(f"- {row[0]} ({row[1]})")
            if row[0] == 'name':
                found_name = True
        
        if not found_name:
            print("\n❌ 'name' column is MISSING!")
        else:
            print("\n✅ 'name' column FOUND.")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_schema())
