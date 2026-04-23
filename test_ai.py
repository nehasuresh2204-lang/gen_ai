import asyncio
import os
from dotenv import load_dotenv
from app.agent import UniversalManager

# 1. Load your Groq Key from .env
load_dotenv()

async def interactive_test():
    print("--- 🚀 AGENTIC AI TERMINAL TEST ---")
    
    # 2. Get User Inputs
    start_url = input("🌐 Enter the starting URL: ")
    user_goal = input("🎯 What is your goal? (e.g., 'Find mobiles under 10k'): ")
    fields_input = input("📋 Enter fields to extract (comma-separated, e.g., 'name, price, rating'): ")
    
    # Process the fields into a list
    target_fields = [f.strip() for f in fields_input.split(",")]
    
    # 3. Initialize the Manager
    # We pass the goal and the fields to the Manager
    manager = UniversalManager(user_goal=f"{user_goal}. Extract these fields: {target_fields}")
    
    current_url = start_url
    success = False
    
    # 4. The "Hop" Loop (Manual Control for Testing)
    for hop in range(1, 4):  # Limit to 3 hops for testing
        print(f"\n--- 🛰️ HOP {hop}: Exploring {current_url} ---")
        
        # A. Run Extraction
        items, raw_markdown = await manager.run_step(current_url)
        
        # B. Run Validation
        is_valid, message = manager.validate_data(items)
        print(f"🧐 Validation: {message}")
        
        if is_valid:
            print("\n✅ DATA FOUND!")
            for idx, item in enumerate(items[:5], 1):
                print(f"{idx}. {item.fields}")
            success = True
            break
        else:
            # C. If data is trash, find the next link
            print("❌ Data not sufficient. Brain is looking for a better link...")
            
            # To prevent Groq Rate Limits during testing, we wait 5 seconds
            await asyncio.sleep(5) 
            
            next_link = await manager.get_next_link(raw_markdown, current_url)
            
            if next_link and next_link.startswith("http"):
                current_url = next_link
            else:
                print("🚫 No more valid links found. Stopping.")
                break

    if not success:
        print("\n🏁 Testing finished. Agent could not find valid data within the hop limit.")

if __name__ == "__main__":
    asyncio.run(interactive_test())