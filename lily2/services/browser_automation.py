"""
Browser Automation Service - Playwright Integration
Provides web browser control for autonomous agent
"""
import asyncio
from typing import Optional, Dict, Any, List
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, ElementHandle
from utils.logger import setup_logger

logger = setup_logger(__name__)


class BrowserAutomation:
    """
    Browser automation using Playwright.
    Provides navigation, element interaction, form filling, and screenshots.
    """
    
    def __init__(self, headless: bool = False):
        """
        Initialize browser automation.
        
        Args:
            headless: Run browser in headless mode (no visible window)
        """
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
        logger.info(f"[BROWSER] Initialized (headless={headless})")
    
    async def start(self):
        """Start the browser instance"""
        if self.browser:
            return  # Already started
        
        logger.info("[BROWSER] Starting browser...")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        logger.info("[OK] Browser started successfully")
    
    async def stop(self):
        """Stop the browser instance"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        
        self.page = None
        self.context = None
        self.browser = None
        self.playwright = None
        logger.info("[BROWSER] Stopped")
    
    async def navigate_to(self, url: str, wait_until: str = "domcontentloaded") -> bool:
        """
        Navigate to a URL.
        
        Args:
            url: URL to navigate to
            wait_until: When to consider navigation complete
                       Options: "load", "domcontentloaded", "networkidle"
        
        Returns:
            bool: Success status
        """
        try:
            await self.start()  # Ensure browser is running
            
            logger.info(f"[>] Navigating to: {url}")
            await self.page.goto(url, wait_until=wait_until, timeout=30000)
            logger.info(f"[OK] Navigation complete")
            return True
            
        except Exception as e:
            logger.error(f"[X] Navigation failed: {e}")
            return False
    
    async def find_element(
        self, 
        selector: Optional[str] = None, 
        text: Optional[str] = None,
        fuzzy: bool = False
    ) -> Optional[ElementHandle]:
        """
        Find an element by CSS selector or text content.
        
        Args:
            selector: CSS selector (e.g., "#submit-button", ".btn-primary")
            text: Text content to search for
            fuzzy: Allow partial text matches
        
        Returns:
            ElementHandle or None if not found
        """
        try:
            await self.start()
            
            if selector:
                logger.debug(f"[SEARCH] Finding element: {selector}")
                element = await self.page.query_selector(selector)
                if element:
                    logger.debug("[OK] Element found")
                    return element
            
            if text:
                logger.debug(f"[SEARCH] Finding by text: {text}")
                if fuzzy:
                    # Partial text match
                    element = await self.page.query_selector(f"text={text}")
                else:
                    # Exact text match
                    element = await self.page.query_selector(f"text='{text}'")
                
                if element:
                    logger.debug("[OK] Element found by text")
                    return element
            
            logger.warning("[!] Element not found")
            return None
            
        except Exception as e:
            logger.error(f"[X] Find element failed: {e}")
            return None
    
    async def click_element(
        self, 
        selector: Optional[str] = None,
        text: Optional[str] = None,
        element: Optional[ElementHandle] = None
    ) -> bool:
        """
        Click an element.
        
        Args:
            selector: CSS selector
            text: Text to find and click
            element: Pre-found element handle
        
        Returns:
            bool: Success status
        """
        try:
            await self.start()
            
            if element:
                logger.info("[CLICK] Clicking element")
                await element.click()
            elif selector or text:
                found_elem = await self.find_element(selector=selector, text=text)
                if found_elem:
                    await found_elem.click()
                else:
                    logger.error("[X] Element to click not found")
                    return False
            else:
                raise ValueError("Must provide selector, text, or element")
            
            logger.info("[OK] Click successful")
            await asyncio.sleep(0.5)  # Wait for UI to respond
            return True
            
        except Exception as e:
            logger.error(f"[X] Click failed: {e}")
            return False
    
    async def type_text(
        self, 
        text: str,
        selector: Optional[str] = None,
        element: Optional[ElementHandle] = None,
        clear_first: bool = True
    ) -> bool:
        """
        Type text into an input field.
        
        Args:
            text: Text to type
            selector: CSS selector of input field
            element: Pre-found element handle
            clear_first: Clear existing text first
        
        Returns:
            bool: Success status
        """
        try:
            await self.start()
            
            if element:
                target = element
            elif selector:
                target = await self.find_element(selector=selector)
                if not target:
                    logger.error("[X] Input field not found")
                    return False
            else:
                # Type into focused element
                if clear_first:
                    await self.page.keyboard.press("Control+A")
                    await self.page.keyboard.press("Backspace")
                
                logger.info(f"[TYPE] Typing: {text}")
                await self.page.keyboard.type(text)
                return True
            
            # Type into specific element
            if clear_first:
                await target.fill("")  # Clear field
            
            logger.info(f"[TYPE] Typing into element: {text}")
            await target.type(text)
            logger.info("[OK] Text entered")
            return True
            
        except Exception as e:
            logger.error(f"[X] Type text failed: {e}")
            return False
    
    async def press_key(self, key: str) -> bool:
        """
        Press a keyboard key.
        
        Args:
            key: Key name (Enter, Tab, Escape, etc.)
        
        Returns:
            bool: Success status
        """
        try:
            await self.start()
            
            logger.info(f"[KEY] Pressing: {key}")
            await self.page.keyboard.press(key)
            await asyncio.sleep(0.3)
            logger.info("[OK] Key pressed")
            return True
            
        except Exception as e:
            logger.error(f"[X] Press key failed: {e}")
            return False
    
    async def screenshot(self, path: Optional[str] = None) -> Optional[bytes]:
        """
        Take a screenshot of the current page.
        
        Args:
            path: Optional file path to save screenshot
        
        Returns:
            Screenshot bytes or None
        """
        try:
            await self.start()
            
            logger.info("[SCREENSHOT] Capturing page")
            screenshot_bytes = await self.page.screenshot(
                path=path,
                full_page=True
            )
            
            if path:
                logger.info(f"[OK] Screenshot saved: {path}")
            else:
                logger.info("[OK] Screenshot captured")
            
            return screenshot_bytes
            
        except Exception as e:
            logger.error(f"[X] Screenshot failed: {e}")
            return None
    
    async def get_page_title(self) ->str:
        """Get the current page title"""
        try:
            await self.start()
            title = await self.page.title()
            return title
        except Exception as e:
            logger.error(f"[X] Get title failed: {e}")
            return ""
    
    async def get_page_url(self) -> str:
        """Get the current page URL"""
        try:
            await self.start()
            return self.page.url
        except Exception as e:
            logger.error(f"[X] Get URL failed: {e}")
            return ""
    
    async def scroll(self, direction: str = "down", amount: int = 500) -> bool:
        """
        Scroll the page.
        
        Args:
            direction: "up" or "down"
            amount: Pixels to scroll
        
        Returns:
            bool: Success status
        """
        try:
            await self.start()
            
            scroll_y = amount if direction == "down" else -amount
            await self.page.evaluate(f"window.scrollBy(0, {scroll_y})")
            logger.info(f"[SCROLL] Scrolled {direction} {amount}px")
            return True
            
        except Exception as e:
            logger.error(f"[X] Scroll failed: {e}")
            return False
    
    async def wait_for_selector(self, selector: str, timeout: int = 5000) -> bool:
        """
        Wait for an element to appear.
        
        Args:
            selector: CSS selector
            timeout: Max wait time in milliseconds
        
        Returns:
            bool: True if element appeared
        """
        try:
            await self.start()
            
            logger.info(f"[WAIT] Waiting for: {selector}")
            await self.page.wait_for_selector(selector, timeout=timeout)
            logger.info("[OK] Element appeared")
            return True
            
        except Exception as e:
            logger.warning(f"[!] Element did not appear: {e}")
            return False
