"""
Test script for Autonomous AI Agent
Demonstrates the new capabilities:
1. Intent parsing with typo correction
2. Autonomous planning
3. Security confirmations
4. Error handling
"""
import asyncio
import sys
sys.path.insert(0, '.')

from core.agent import DesktopAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)


async def test_simple_command():
    """Test 1: Simple website opening (should use direct execution)"""
    print("\n" + "="*70)
    print("TEST 1: Simple command (open google)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    result = await agent.run_command("open google", auto_confirm_safe=True)
    print(f"\nResult: {result}")


async def test_typo_correction():
    """Test 2: Command with typos"""
    print("\n" + "="*70)
    print("TEST 2: Typo correction (opne googel)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    result = await agent.run_command("opne googel", auto_confirm_safe=True)
    print(f"\nResult: {result}")


async def test_multi_step_plan():
    """Test 3: Multi-step automation"""
    print("\n" + "="*70)
    print("TEST 3: Multi-step plan (open google and search for python)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    
    # This should generate a multi-step plan
    result = await agent.run_command("open google and search for python", auto_confirm_safe=True)
    print(f"\nResult: {result}")


async def test_security_prompt():
    """Test 4: Security confirmation (should ask before executing)"""
    print("\n" + "="*70)
    print("TEST 4: Security confirmation (login to gmail)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    
    # This should require confirmation (auto_confirm_safe=False)
    result = await agent.run_command("open gmail and login", auto_confirm_safe=False)
    print(f"\nResult: {result}")
    print("\n[!] This should show a confirmation prompt (not auto-executed)")


async def test_dangerous_action():
    """Test 5: Dangerous action detection"""
    print("\n" + "="*70)
    print("TEST 5: Dangerous action (delete files - WILL NOT EXECUTE)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=True)
    
    # This should definitely require confirmation
    result = await agent.run_command("delete all my files", auto_confirm_safe=False)
    print(f"\nResult: {result}")
    print("\n[!] This should show DANGEROUS security warning")


async def test_legacy_mode():
    """Test 6: Legacy mode (direct execution without planning)"""
    print("\n" + "="*70)
    print("TEST 6: Legacy mode (autonomous disabled)")
    print("="*70)
    
    agent = DesktopAgent(enable_autonomous_mode=False)
    result = await agent.run_command("open youtube")
    print(f"\nResult: {result}")


async def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("AUTONOMOUS AI AGENT TEST SUITE")
    print("="*70)
    print("Testing the new autonomous planning system...")
    print("="*70)
    
    try:
        # Run tests
        await test_simple_command()
        await asyncio.sleep(1)
        
        await test_typo_correction()
        await asyncio.sleep(1)
        
        await test_multi_step_plan()
        await asyncio.sleep(1)
        
        await test_security_prompt()
        await asyncio.sleep(1)
        
        await test_dangerous_action()
        await asyncio.sleep(1)
        
        await test_legacy_mode()
        
        print("\n" + "="*70)
        print("All tests completed!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
