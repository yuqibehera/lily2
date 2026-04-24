import asyncio
import sys
from core.agent import DesktopAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)

async def main():
    print("\n" + "="*50)
    print(" LILY AI DESKTOP AGENT (GROQ EDITION)")
    print("="*50)
    print("Commands: 'open google', 'search youtube for...', etc.")
    print("Type 'exit' to quit.\n")
    
    agent = DesktopAgent()
    
    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ["exit", "quit"]:
                break
            
            # Using the robust run_command method
            reply = await agent.run_command(user_input)
            print(f"Lily: {reply}\n")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())