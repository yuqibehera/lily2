"""
Test Browser Automation - Phase 2
Demonstrates new browser automation capabilities
"""
import asyncio
from services.browser_automation import BrowserAutomation
from core.browser_tools import (
    browser_navigate,
    browser_click,
    browser_type,
    browser_press_key,
    browser_scroll,
    browser_screenshot,
    browser_get_title,
    browser_close
)


async def test_browser_service():
    """Test the low-level browser automation service"""
    print("\n" + "="*70)
    print("TEST 1: Browser Automation Service (Async)")
    print("="*70)
    
    browser = BrowserAutomation(headless=False)
    
    try:
        # Test 1: Navigate to Google
        print("\n[TEST] Navigating to Google...")
        success = await browser.navigate_to("https://www.google.com")
        print(f"Result: {success}")
        
        await asyncio.sleep(2)
        
        # Test 2: Get page title
        print("\n[TEST] Getting page title...")
        title = await browser.get_page_title()
        print(f"Title: {title}")
        
        # Test 3: Type in search box
        print("\n[TEST] Typing into search box...")
        success = await browser.type_text("Playwright automation", selector="textarea[name='q']")
        print(f"Result: {success}")
        
        await asyncio.sleep(1)
        
        # Test 4: Press Enter
        print("\n[TEST] Pressing Enter...")
        success = await browser.press_key("Enter")
        print(f"Result: {success}")
        
        await asyncio.sleep(3)
        
        # Test 5: Take screenshot
        print("\n[TEST] Taking screenshot...")
        screenshot = await browser.screenshot("test_google_search.png")
        print(f"Screenshot saved: {screenshot is not None}")
        
        await asyncio.sleep(2)
        
    finally:
        await browser.stop()
        print("\n[OK] Browser test complete")


def test_browser_tools():
    """Test the sync browser tool wrappers"""
    print("\n" + "="*70)
    print("TEST 2: Browser Tools (Sync Wrappers)")
    print("="*70)
    
    try:
        # Test 1: Navigate
        print("\n[TEST] Navigate to Wikipedia...")
        result = browser_navigate("https://www.wikipedia.org")
        print(result)
        
        import time
        time.sleep(3)
        
        # Test 2: Get title
        print("\n[TEST] Get page title...")
        title = browser_get_title()
        print(f"Title: {title}")
        
        # Test 3: Scroll
        print("\n[TEST] Scroll down...")
        result = browser_scroll("down", 300)
        print(result)
        
        time.sleep(2)
        
        # Test 4: Screenshot
        print("\n[TEST] Take screenshot...")
        result = browser_screenshot("test_wikipedia.png")
        print(result)
        
        time.sleep(1)
        
    finally:
        result = browser_close()
        print(f"\n{result}")  
        print("[OK] Tool test complete")


async def test_google_search_workflow():
    """Test complete automated Google search workflow"""
    print("\n" + "="*70)
    print("TEST 3: Complete Google Search Workflow")
    print("="*70)
    
    browser = BrowserAutomation(headless=False)
    
    try:
        print("\n[1] Opening Google...")
        await browser.navigate_to("https://www.google.com")
        await asyncio.sleep(2)
        
        print("[2] Finding search box...")
        search_box = await browser.find_element(selector="textarea[name='q']")
        if search_box:
            print("[OK] Search box found")
        
        print("[3] Typing search query...")
        await browser.type_text("autonomous AI agents", selector="textarea[name='q']")
        await asyncio.sleep(1)
        
        print("[4] Pressing Enter...")
        await browser.press_key("Enter")
        await asyncio.sleep(3)
        
        print("[5] Getting results page title...")
        title = await browser.get_page_title()
        print(f"[OK] Page title: {title}")
        
        print("[6] Taking screenshot of results...")
        await browser.screenshot("test_search_results.png")
        print("[OK] Screenshot saved")
        
        print("\n[DONE] Workflow completed successfully!")
        
    except Exception as e:
        print(f"[ERROR] Workflow failed: {e}")
    finally:
        await browser.stop()


async def main():
    """Run all browser automation tests"""
    print("\n" + "="*70)
    print("BROWSER AUTOMATION TEST SUITE - PHASE 2")
    print("="*70)
    print("Testing Playwright integration and browser tools")
    print("="*70)
    
    # Test 1: Async service
    await test_browser_service()
    
    await asyncio.sleep(2)
    
    # Test 2: Sync wrappers
    test_browser_tools()
    
    await asyncio.sleep(2)
    
    # Test 3: Complete workflow
    await test_google_search_workflow()
    
    print("\n" + "="*70)
    print("ALL BROWSER TESTS COMPLETE!")
    print("="*70)


if __name__ == "__main__":
    asyncio.run(main())
