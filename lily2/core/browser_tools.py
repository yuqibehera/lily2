"""
Browser Tools - Integration with Agent Tool System
Provides browser automation tools for the autonomous agent
"""
import asyncio
from services.browser_automation import BrowserAutomation
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Global browser instance (singleton pattern)
_browser_instance: BrowserAutomation = None


def get_browser() -> BrowserAutomation:
    """Get or create the global browser instance"""
    global _browser_instance
    if _browser_instance is None:
        _browser_instance = BrowserAutomation(headless=False)
    return _browser_instance


# === SYNCHRONOUS WRAPPERS FOR ASYNC FUNCTIONS ===
# The agent's tool system expects sync functions, so we wrap async ones

def browser_navigate(url: str) -> str:
    """
    Navigate browser to a URL.
    
    Args:
        url: URL to visit
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    # Run async function in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        success = loop.run_until_complete(browser.navigate_to(url))
        if success:
            return f"[OK] Navigated to {url}"
        else:
            return f"[X] Failed to navigate to {url}"
    finally:
        loop.close()


def browser_click(selector: str = None, text: str = None) -> str:
    """
    Click an element in the browser.
    
    Args:
        selector: CSS selector (optional)
        text: Text content to find and click (optional)
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        success = loop.run_until_complete(
            browser.click_element(selector=selector, text=text)
        )
        if success:
            target = selector or text
            return f"[OK] Clicked: {target}"
        else:
            return f"[X] Click failed"
    finally:
        loop.close()


def browser_type(text: str, selector: str = None) -> str:
    """
    Type text into a field in the browser.
    
    Args:
        text: Text to type
        selector: CSS selector of input field (optional, uses focused element if not provided)
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        success = loop.run_until_complete(
            browser.type_text(text, selector=selector)
        )
        if success:
            return f"[OK] Typed: {text}"
        else:
            return f"[X] Type failed"
    finally:
        loop.close()


def browser_press_key(key: str) -> str:
    """
    Press a keyboard key in the browser.
    
    Args:
        key: Key name (Enter, Tab, Escape, etc.)
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        success = loop.run_until_complete(browser.press_key(key))
        if success:
            return f"[OK] Pressed: {key}"
        else:
            return f"[X] Press key failed"
    finally:
        loop.close()


def browser_scroll(direction: str = "down", amount: int = 500) -> str:
    """
    Scroll the browser page.
    
    Args:
        direction: "up" or "down"
        amount: Pixels to scroll
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        success = loop.run_until_complete(browser.scroll(direction, amount))
        if success:
            return f"[OK] Scrolled {direction} {amount}px"
        else:
            return f"[X] Scroll failed"
    finally:
        loop.close()


def browser_screenshot(path: str = "screenshot.png") -> str:
    """
    Take a screenshot of the browser.
    
    Args:
        path: File path to save screenshot
    
    Returns:
        Status message
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(browser.screenshot(path))
        if result:
            return f"[OK] Screenshot saved: {path}"
        else:
            return f"[X] Screenshot failed"
    finally:
        loop.close()


def browser_get_title() -> str:
    """
    Get the current page title.
    
    Returns:
        Page title
    """
    browser = get_browser()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        title = loop.run_until_complete(browser.get_page_title())
        return title or "[No title]"
    finally:
        loop.close()


def browser_close() -> str:
    """
    Close the browser.
    
    Returns:
        Status message
    """
    global _browser_instance
    
    if _browser_instance:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(_browser_instance.stop())
            _browser_instance = None
            return "[OK] Browser closed"
        finally:
            loop.close()
    else:
        return "[!] Browser not running"


# === TOOL REGISTRY ===
# Register browser tools for use by the agent

BROWSER_TOOLS = {
    "browser_navigate": browser_navigate,
    "browser_click": browser_click,
    "browser_type": browser_type,
    "browser_press_key": browser_press_key,
    "browser_scroll": browser_scroll,
    "browser_screenshot": browser_screenshot,
    "browser_get_title": browser_get_title,
    "browser_close": browser_close,
}
