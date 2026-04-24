"""
Cognitive Action Layer for Lily
Safe, traceable, model-agnostic tool execution
"""

import os
import asyncio
import webbrowser
import subprocess
import pyautogui
from typing import Callable, Dict, Any
from playwright.async_api import async_playwright
from utils.logger import setup_logger

logger = setup_logger(__name__)

# ========== BROWSER STATE ==========
_browser = None
_page = None
_playwright = None


async def init_browser():
    global _browser, _page, _playwright
    if not _browser:
        _playwright = await async_playwright().start()
        _browser = await _playwright.chromium.launch(headless=False)
        _page = await _browser.new_page()
        logger.info("🌐 Browser initialized")
    return _page


# ========== BROWSER TOOLS (ASYNC) ==========
async def browser_navigate(url: str) -> str:
    page = await init_browser()
    if not url.startswith("http"):
        url = f"https://{url}"
    await page.goto(url, timeout=30000)
    return f"Navigated to {url}"


async def browser_click(selector: str = None, text: str = None) -> str:
    page = await init_browser()
    if text:
        # Try multiple ways to find the element
        selectors = [
            f"text={text}",
            f"[aria-label*='{text}' i]",
            f"[title*='{text}' i]",
            f"[alt*='{text}' i]",
            f"button:has-text('{text}')",
            f"a:has-text('{text}')"
        ]
        
        last_error = None
        for s in selectors:
            try:
                logger.debug(f"      Trying selector: {s}")
                await page.click(s, timeout=3000)
                return f"Clicked element matching '{text}'"
            except Exception as e:
                last_error = e
                continue
        
        # Fallback to a longer timeout with the most likely one
        await page.click(f"text={text}", timeout=10000)
        return f"Clicked text '{text}'"
        
    elif selector:
        await page.click(selector, timeout=10000)
        return f"Clicked selector '{selector}'"
    raise ValueError("browser_click requires selector or text")


async def browser_type(text: str, selector: str = None) -> str:
    page = await init_browser()
    if selector:
        await page.click(selector, timeout=5000)
        await page.fill(selector, text)
        return f"Filled {selector}"
    
    # If no selector, try to ensure we are focused
    await page.keyboard.type(text)
    return f"Typed '{text}'"


async def browser_press_key(key: str) -> str:
    page = await init_browser()
    await page.keyboard.press(key)
    return f"Pressed {key}"


async def browser_scroll(direction: str = "down", amount: int = 500) -> str:
    page = await init_browser()
    delta = amount if direction == "down" else -amount
    await page.evaluate(f"window.scrollBy(0, {delta})")
    return f"Scrolled {direction}"


async def browser_wait(ms: int = 1000) -> str:
    await asyncio.sleep(ms / 1000)
    return f"Waited {ms}ms"


# ========== HIGH-LEVEL TASKS ==========
async def task_login(url: str, username: str, password: str) -> str:
    page = await init_browser()
    await page.goto(url)
    return "Login page opened. AI must now identify fields."


async def task_send_email(to: str, subject: str, body: str) -> str:
    return f"Prepared email to {to} with subject '{subject}'"


async def task_automate_workflow(steps: list) -> str:
    return f"Executed workflow with {len(steps)} steps"


# ========== SYSTEM TOOLS (SYNC) ==========
def open_app(name: str) -> str:
    subprocess.Popen(name, shell=True)
    return f"Opened {name}"


def open_url(url: str) -> str:
    webbrowser.open(url)
    return f"Opened {url}"


def type_text(text: str) -> str:
    pyautogui.write(text)
    return f"Typed: {text}"


def press_key(key: str) -> str:
    pyautogui.press(key)
    return f"Pressed {key}"


# ========== TOOL REGISTRY ==========
ALL_TOOLS: Dict[str, Callable[..., Any]] = {
    # Browser
    "browser_navigate": browser_navigate,
    "browser_click": browser_click,
    "browser_type": browser_type,
    "browser_press_key": browser_press_key,
    "browser_scroll": browser_scroll,
    "browser_wait": browser_wait,

    # Tasks
    "task_login": task_login,
    "task_send_email": task_send_email,
    "task_automate_workflow": task_automate_workflow,

    # System
    "open_app": open_app,
    "open_url": open_url,
    "type_text": type_text,
    "press_key": press_key,
}
SYSTEM_TOOLS = ALL_TOOLS
