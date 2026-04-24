import asyncio
import sys
import os
sys.path.insert(0, '.')

from core.agent import DesktopAgent
from core.schema import SecurityLevel

async def test_confirmation_flow():
    print("\n" + "="*70)
    print("TEST: Confirmation Flow (yes/no)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    
    # 1. Trigger a plan that requires confirmation
    print("\n[Action] Requesting: 'open gmail and switch account'")
    result1 = await agent.run_command("open gmail and switch account", auto_confirm_safe=False)
    
    if "SECURITY CONFIRMATION REQUIRED" in result1:
        print("✅ Received confirmation prompt as expected.")
    else:
        print("❌ Did not receive confirmation prompt.")
        return

    # 2. Say 'yes' to confirm
    print("\n[Action] Confirming with: 'yes'")
    result2 = await agent.run_command("yes")
    
    print(f"\nResult after 'yes': {result2}")
    
    if "Executing plan" in result2 or "✅" in result2:
        print("\n✅ SUCCESS: Agent proceeded to execute the plan.")
    elif "Affirmative" in result2:
        print("\n❌ FAILURE: Agent gave a generic response instead of executing.")
    else:
        print(f"\n❓ Unknown response: {result2}")

if __name__ == "__main__":
    asyncio.run(test_confirmation_flow())
