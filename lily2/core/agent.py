import os
import json
import asyncio
from typing import List, Dict, Any, Optional
from difflib import get_close_matches
from groq import Groq
from dotenv import load_dotenv
from core.tools import SYSTEM_TOOLS
from core.intent_parser import IntentParser
from core.planner import AutonomousPlanner
from core.security import SecurityManager
from core.schema import ExecutionPlan, ExecutionResult, IntentType, SecurityLevel, ToolCall, ActionStep
from utils.logger import setup_logger
from config import settings

logger = setup_logger(__name__)
load_dotenv()

class DesktopAgent:
    """
    Autonomous AI Desktop Agent with human-like task understanding.
    
    Features:
    - Natural language understanding with typo tolerance
    - Autonomous planning (Think → Plan → Execute)
    - Security confirmations for dangerous actions
    - Error handling with retry logic
    - Fallback to simple execution for basic commands
    """
    
    def __init__(self, enable_autonomous_mode: bool = True):
        self.provider = "groq"
        self.tools = list(SYSTEM_TOOLS.values())
        self.conversation_history = []
        self.enable_autonomous_mode = enable_autonomous_mode
        
        # Initialize autonomous components
        if enable_autonomous_mode:
            self.intent_parser = IntentParser()
            self.planner = AutonomousPlanner()
            self.security_manager = SecurityManager()
            self.pending_plan: Optional[ExecutionPlan] = None
            logger.info("🤖 Autonomous mode ENABLED")
        else:
            logger.info("⚡ Direct execution mode (legacy)")
        
        self.system_instruction = (
            "You are Lily, a JARVIS-level AI desktop assistant. "
            "You can control the user's computer, open any app or website, and execute commands. "
            "Be concise, smart, and helpful like Tony Stark's JARVIS."
        )

        self._setup_groq()

    def _setup_groq(self):
        api_key = settings.GROQ_API_KEY
        if not api_key or "your_groq_key" in api_key or not api_key.startswith("gsk_"):
            logger.error(f"GROQ_API_KEY is missing or invalid. Must start with 'gsk_'. Current: {api_key}")
            return
            
        self.client = Groq(api_key=api_key)
        self.model_name = settings.GROQ_MODEL
        logger.info(f"🚀 JARVIS Mode Activated: {settings.GROQ_MODEL}")

    async def run_command(self, user_input: str, auto_confirm_safe: bool = False) -> str:
        """
        Main entry point for executing user commands.
        
        Workflow:
        1. Parse intent from natural language
        2. Generate execution plan if needed
        3. Check security and get confirmation if required
        4. Execute plan step-by-step
        5. Handle errors with retry logic
        
        Args:
            user_input: User's natural language request
            auto_confirm_safe: If True, auto-approve safe actions without asking
            
        Returns:
            Result message to display to user
        """
        logger.info(f"🎯 Command: {user_input}")
        
        if not hasattr(self, 'client'):
            return "⚠️ Groq not initialized. Check your API key in .env (must start with 'gsk_')."

        try:
            # AUTONOMOUS MODE: Use intent parser + planner
            if self.enable_autonomous_mode:
                return await self._run_autonomous(user_input, auto_confirm_safe)
            # LEGACY MODE: Direct execution
            else:
                return await self._run_groq(user_input)
                
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            if "quota" in str(e).lower() or "429" in str(e):
                return "⚠️ [QUOTA EXCEEDED] Groq API limit reached."
            if "401" in str(e) or "invalid_api_key" in str(e).lower():
                return "❌ [INVALID KEY] Bad Groq API key. Must start with 'gsk_'."
            return f"Error: {str(e)}"
    
    async def _run_autonomous(self, user_input: str, auto_confirm_safe: bool) -> str:
        """
        Autonomous execution with planning and security checks.
        
        Steps:
        1. Parse intent
        2. Check if planning needed
        3. Generate plan if complex task
        4. Security check + confirmation
        5. Execute plan
        """
        # STEP 0: Check for pending plan confirmation
        affirmatives = ["yes", "do it", "confirm", "proceed", "ok", "yep", "sure"]
        negatives = ["no", "stop", "cancel", "don't", "abort", "nah"]
        
        if self.pending_plan:
            if any(word in user_input.lower() for word in affirmatives):
                plan = self.pending_plan
                self.pending_plan = None
                logger.info("📋 User confirmed pending plan. Executing...")
                result = await self.execute_plan(plan)
                return result.message
            elif any(word in user_input.lower() for word in negatives):
                self.pending_plan = None
                logger.info("📋 User cancelled pending plan.")
                return "Operation cancelled. How else can I help?"
            else:
                logger.info("📋 User provided new input, discarding pending plan.")
                self.pending_plan = None

        # STEP 1: Parse Intent
        logger.info("📋 STEP 1: Understanding intent...")
        intent = await self.intent_parser.parse(user_input)
        
        # STEP 2: Decide execution path
        # For simple, safe tasks - use direct execution (faster)
        if not intent.requires_steps and intent.security_level == SecurityLevel.SAFE:
            logger.info("⚡ Simple task detected - using direct execution")
            return await self._run_groq(user_input)
        
        # STEP 3: Generate Plan (for complex tasks)
        logger.info("📋 STEP 2: Creating execution plan...")
        plan = await self.planner.create_plan(intent, user_input)
        
        logger.info(f"\n🎯 PLAN GENERATED:")
        for step in plan.steps:
            logger.info(f"  Step {step.step_number}: {step.description}")
        
        # STEP 4: Security Check
        logger.info("📋 STEP 3: Security validation...")
        if self.security_manager.requires_confirmation(plan) and not auto_confirm_safe:
            # Store for next turn
            self.pending_plan = plan
            return self._format_plan_for_confirmation(plan)
        
        # STEP 5: Execute Plan
        logger.info("📋 STEP 4: Executing plan...")
        result = await self.execute_plan(plan)
        
        return result.message
    
    def _format_plan_for_confirmation(self, plan: ExecutionPlan) -> str:
        """Format plan for user confirmation"""
        return self.security_manager.get_confirmation_prompt(plan)


    async def _run_groq(self, user_input: str) -> str:
        """JARVIS-level command parsing with smart website/app detection"""
        user_lower = user_input.lower().strip()
        
        # === YOUTUBE SEARCH (Smart detection) ===
        if "youtube" in user_lower and any(word in user_lower for word in ["search", "find", "look", "for"]):
            query = user_input.lower()
            for phrase in ["search youtube for", "youtube search for", "search for on youtube", 
                          "find on youtube", "look for on youtube", "open youtube and search for",
                          "youtube", "search", "for", "find", "look", "and", "open"]:
                query = query.replace(phrase, "")
            query = query.strip()
            
            if query:
                SYSTEM_TOOLS["search_youtube"](query)
                return f"✅ Searching YouTube: '{query}'"
            else:
                SYSTEM_TOOLS["open_url"]("https://www.youtube.com")
                return "✅ Opened YouTube!"
        
        # === POPULAR WEBSITES (Auto-detect before app matching) ===
        website_mappings = {
            # Social Media
            "facebook": "https://www.facebook.com", "fb": "https://www.facebook.com",
            "instagram": "https://www.instagram.com", "insta": "https://www.instagram.com",
            "twitter": "https://www.twitter.com", "x": "https://twitter.com",
            "linkedin": "https://www.linkedin.com", "tiktok": "https://www.tiktok.com",
            "snapchat": "https://www.snapchat.com", "reddit": "https://www.reddit.com",
            "pinterest": "https://www.pinterest.com", "tumblr": "https://www.tumblr.com",
            
            # Communication
            "whatsapp web": "https://web.whatsapp.com", "telegram web": "https://web.telegram.org",
            "discord web": "https://discord.com/app", "slack web": "https://slack.com",
            
            # Entertainment
            "youtube": "https://www.youtube.com", "netflix": "https://www.netflix.com",
            "twitch": "https://www.twitch.tv", "spotify web": "https://open.spotify.com",
            "prime video": "https://www.primevideo.com", "hulu": "https://www.hulu.com",
            
            # Search/Tools
            "google": "https://www.google.com", "gmail": "https://mail.google.com",
            "yahoo": "https://www.yahoo.com", "bing": "https://www.bing.com",
            "chatgpt": "https://chat.openai.com", "claude": "https://claude.ai",
            "github": "https://github.com", "gitlab": "https://gitlab.com",
            "stackoverflow": "https://stackoverflow.com", "stack overflow": "https://stackoverflow.com",
            
            # Design & Dev Tools
            "figma": "https://www.figma.com", "canva": "https://www.canva.com",
            "dribbble": "https://dribbble.com", "behance": "https://www.behance.net",
            "notion": "https://www.notion.so", "miro": "https://miro.com",
            "trello": "https://trello.com", "asana": "https://app.asana.com",
            "jira": "https://www.atlassian.com/software/jira",
            "codepen": "https://codepen.io", "codesandbox": "https://codesandbox.io",
            
            # Shopping
            "amazon": "https://www.amazon.com", "ebay": "https://www.ebay.com",
            "flipkart": "https://www.flipkart.com", "myntra": "https://www.myntra.com",
            "etsy": "https://www.etsy.com", "shopify": "https://www.shopify.com",
            
            # News/Media
            "wikipedia": "https://www.wikipedia.org", "wiki": "https://www.wikipedia.org",
            "bbc": "https://www.bbc.com", "cnn": "https://www.cnn.com",
            "medium": "https://medium.com", "substack": "https://substack.com",
        }
        
        # Check if user wants to open a known website
        if any(word in user_lower for word in ["open", "launch", "go to", "visit"]):
            # Extract the key term
            search_term = user_input.lower()
            for word in ["open", "launch", "start", "go", "to", "visit", "the", "website", "site"]:
                search_term = search_term.replace(word, "")
            search_term = search_term.strip()
            
            # Fuzzy match with STRICT threshold (80% accuracy)
            matched_site = get_close_matches(search_term, website_mappings.keys(), n=1, cutoff=0.8)
            
            if matched_site:
                url = website_mappings[matched_site[0]]
                SYSTEM_TOOLS["open_url"](url)
                return f"✅ Opened {matched_site[0].title()} in browser!"
            
            # CHECK DESKTOP APPS FIRST before treating as website
            # Define desktop apps
            app_mappings = {
                # Browsers
                "chrome": "chrome", "google chrome": "chrome", "browser": "chrome",
                "firefox": "firefox", "edge": "msedge", "microsoft edge": "msedge",
                
                # Office
                "word": "winword", "microsoft word": "winword", "notepad": "notepad",
                "excel": "excel", "powerpoint": "powerpnt", "outlook": "outlook",
                
                # System
                "calculator": "calc", "calc": "calc", "paint": "mspaint",
                "explorer": "explorer", "file explorer": "explorer", "files": "explorer",
                "cmd": "cmd", "command prompt": "cmd", "terminal": "cmd",
                "powershell": "powershell", "task manager": "taskmgr",
                
                # Dev Tools
                "vscode": "code", "visual studio code": "code", "code": "code",
                "vs": "code", "visual studio": "devenv",
                
                # Desktop Apps (not websites)
                "spotify": "spotify", "discord": "discord", "slack": "slack",
                "teams": "teams", "zoom": "zoom", "telegram": "telegram",
                "vlc": "vlc", "obs": "obs", "photoshop": "photoshop",
            }
            
            # Check if it's a known desktop app
            matched_app = get_close_matches(search_term, app_mappings.keys(), n=1, cutoff=0.7)
            
            if matched_app:
                actual_app = app_mappings[matched_app[0]]
                SYSTEM_TOOLS["open_app"](actual_app)
                return f"✅ Launched {matched_app[0].title()} app!"
            
            # FALLBACK: If not a known app, treat as potential website
            # This handles cases like "vercel", "railway", etc.
            if search_term and len(search_term) > 2:
                fallback_url = f"https://www.{search_term}.com"
                SYSTEM_TOOLS["open_url"](fallback_url)
                return f"✅ Attempting to open {search_term}.com in browser!"
        
        # === EXPLICIT URL DETECTION (Any .com, .org, etc.) ===
        url_indicators = [".com", ".org", ".net", ".io", "http", "www.", ".in", ".co", ".ai", ".dev", ".app"]
        if any(domain in user_lower for domain in url_indicators):
            words = user_input.split()
            url = None
            
            for word in words:
                word_clean = word.strip(",.!?")
                if any(domain in word_clean.lower() for domain in url_indicators):
                    url = word_clean
                    break
            
            if not url:
                for word in words:
                    if word.lower() not in ["open", "go", "to", "the", "a", "website", "site"]:
                        url = word.strip(",.!?")
                        if not url.startswith("http"):
                            url = "https://" + url if "." in url else f"https://www.{url}.com"
                        break
            
            if url:
                if not url.startswith("http"):
                    url = "https://" + url
                SYSTEM_TOOLS["open_url"](url)
                return f"✅ Opened: {url}"
        
        
        # === FALLBACK: Use Groq for conversation ===
        messages = [
            {"role": "system", "content": self.system_instruction},
            {"role": "user", "content": user_input}
        ]

        response = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.model_name,
            messages=messages,
            temperature=0.7,
        )
        
        res_text = response.choices[0].message.content
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": res_text})
        return res_text

    async def execute_plan(self, plan: ExecutionPlan) -> ExecutionResult:
        """Execute all steps in a plan"""
        step_results = []
        overall_start = asyncio.get_event_loop().time()
        
        for step in plan.steps:
            logger.info(f"👉 Executing Step {step.step_number}: {step.description}")
            
            success, error = await self._execute_step_with_retry(step, max_retries=2)
            
            step_results.append({
                "step": step.step_number,
                "success": success,
                "error": error
            })
            
            if not success:
                logger.error(f"❌ Plan failed at step {step.step_number}: {error}")
                # Attempt replan? (Omitted for simplicity/current scope)
                return ExecutionResult(
                    success=False,
                    message=f"Plan failed at step {step.step_number}: {error}",
                    step_results=step_results,
                    error=error,
                    execution_time=asyncio.get_event_loop().time() - overall_start
                )
        
        return ExecutionResult(
            success=True,
            message=f"✅ Task completed successfully: {plan.intent.goal}",
            step_results=step_results,
            execution_time=asyncio.get_event_loop().time() - overall_start
        )

    def get_history(self):
        return self.conversation_history

    def clear_history(self):
        self.conversation_history = []
    
    async def _execute_step_with_retry(self, step, max_retries: int):
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"   Attempt {attempt}/{max_retries}")
 
                for tool_call in step.tool_calls:
                   await self._execute_tool_call(tool_call)
                await asyncio.sleep(0.5)

                return True, None
  
            except Exception as e:
                error_msg = str(e)
            logger.warning(f"   ⚠️ Attempt {attempt} failed: {error_msg}")

            if attempt < max_retries:
                wait_time = 2 ** attempt
                logger.info(f"   Retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
            else:
                return False, error_msg

    async def _execute_tool_call(self, tool_call: ToolCall):
        """
        Execute a single tool call with alias normalization.
        """
        raw_name = tool_call.tool_name.lower().strip()

        TOOL_ALIASES = {
            # Website actions
            "open website": "open_url",
            "open site": "open_url",
            "open page": "open_url",
            "go to": "open_url",

            # App actions
            "open app": "open_app",
            "launch": "open_app",

            # Browser actions
            "click": "browser_click",
            "press": "browser_press_key",
            "type": "browser_type",
            "scroll": "browser_scroll",
            "navigate": "browser_navigate",

            # Search
            "search": "browser_type",
        }

        # Normalize tool name
        tool_name = TOOL_ALIASES.get(raw_name, raw_name)
        arguments = tool_call.arguments

        # Smart Element Normalization (Map generic terms to better search strings)
        SMART_ELEMENT_MAPPINGS = {
            "profile picture": "Google Account",
            "profile icon": "Google Account",
            "account picture": "Google Account",
            "switch account": "Add another account",
            "add account": "Add another account",
            "sign out": "Sign out",
            "inbox": "Inbox",
            "compose": "Compose",
            "settings icon": "Settings",
        }

        # Robust Argument Normalization
        if tool_name == "browser_click":
            if "element" in arguments:
                val = arguments.pop("element")
                if not arguments.get("selector") and not arguments.get("text"):
                    # Use map if exists, else original
                    arguments["text"] = SMART_ELEMENT_MAPPINGS.get(val.lower(), val)
            elif "text" in arguments:
                val = arguments["text"]
                arguments["text"] = SMART_ELEMENT_MAPPINGS.get(val.lower(), val)
        
        if tool_name == "browser_type":
            if "text" not in arguments:
                if "value" in arguments: arguments["text"] = arguments.pop("value")
                elif "element" in arguments: arguments["text"] = arguments.pop("element")
                elif "content" in arguments: arguments["text"] = arguments.pop("content")

        logger.debug(f"      🔧 Calling {tool_name}({arguments})")

        # Get tool function
        if tool_name not in SYSTEM_TOOLS:
            raise ValueError(f"Unknown tool: {tool_call.tool_name}")

        tool_func = SYSTEM_TOOLS[tool_name]

        # Run sync tool inside async
        if asyncio.iscoroutinefunction(tool_func):
            result = await tool_func(**arguments)
        else:
            result = await asyncio.to_thread(tool_func, **arguments)
            
        logger.debug(f"      ✓ {result}")

        return result
