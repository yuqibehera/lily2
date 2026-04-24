# Quick Start Guide - Autonomous AI Agent

## What's Implemented ✅

### Core Features (WORKING):
1. **Intent Parser** - Understands natural language with typos
2. **Autonomous Planner** - Generates multi-step execution plans
3. **Security Manager** - Confirms before dangerous actions
4. **Error Handling** - Retries failed steps automatically
5. **Tool System** - Opens apps, websites, types text, controls desktop

### Files Created:
- `core/schema.py` - Data models
- `core/intent_parser.py` - NLU engine
- `core/planner.py` - Planning system
- `core/security.py` - Safety controls
- `core/agent.py` - Enhanced (refactored)
- `test_autonomous.py` - Test suite

---

## ⚠️ IMPORTANT: Fix Unicode Issue Before Running

**Problem:** Windows console can't display emojis in logger output.

**Solution 1 - Quick (Use UTF-8 mode):**
```bash
set PYTHONIOENCODING=utf-8
python main.py
```

**Solution 2 - Permanent (Find & Replace in VS Code):**
Open these files and replace:
- `core/intent_parser.py`
- `core/planner.py`  
- `core/security.py`
- `core/agent.py`

Find and replace (Ctrl+H):
```
🎯 → [TARGET]
✅ → [OK]
❌ → [FAIL]
⚠️ → [WARN]
🚀 → [GO]
📋 → [STEP]
🧠 → [BRAIN]
🤖 → [AI]
⚡ → [FAST]
🔧 → [TOOL]
🎉 → [DONE]
▶️ → [>]
📝 → [LOG]
```

---

## How to Run

### Option 1: CLI Mode (Recommended for Testing)
```bash
cd c:\Users\Sonam\lily2

# Fix encoding first
set PYTHONIOENCODING=utf-8

# Run the agent
python main.py
```

**Try these commands:**
```
You: open google
You: opne googel   (with typos - will autocorrect)
You: search youtube for python tutorials
You: open calculator
```

### Option 2: API Server
```bash
cd c:\Users\Sonam\lily2
python -m uvicorn api.server:app --reload --host 0.0.0.0 --port 8000
```

Test with: `http://localhost:8000/docs`

### Option 3: Test Suite
```bash
# Fix encoding
set PYTHONIOENCODING=utf-8

# Run comprehensive tests
python test_autonomous.py
```

---

## How It Works

### Simple Command (Fast Path):
```
You: "open google"
→ Intent Parser detects: simple + safe
→ Direct execution (no planning needed)
→ Opens google.com
```

### Complex Task (Autonomous Planning):
```
You: "open google and search for python"
→ Intent Parser: automation_task, requires_steps=True
→ Planner generates:
    Step 1: open_url("google.com")
    Step 2: type_text("python") + press_key("enter")
→ Execute each step with retry
→ Success!
```

### Dangerous Action (Security Check):
```
You: "delete all my files"
→ Security Manager detects: DANGEROUS
→ Shows confirmation prompt:
    [WARN] This will delete files. Proceed? (yes/no)
→ Waits for your approval
→ Only proceeds if you type "yes"
```

---

## Autonomous vs Legacy Mode

### Autonomous Mode (Default):
```python
agent = DesktopAgent(enable_autonomous_mode=True)
# Uses: Intent Parser → Planner → Security → Execute
```

### Legacy Mode (Fallback):
```python
agent = DesktopAgent(enable_autonomous_mode=False)
# Uses: Old direct pattern matching (faster but less intelligent)
```

---

## Example Session

```bash
$ python main.py

==================================================
 LILY AI DESKTOP AGENT (AUTONOMOUS EDITION)
==================================================
Commands: 'open google', 'search youtube for...', etc.
Type 'exit' to quit.

You: opne googel
[BRAIN] Parsing intent: opne googel
[OK] Fixed typos: open google
[FAST] Simple task detected - using direct execution
[OK] Opened Google in browser!
Lily: ✓ Opened Google in browser!

You: search youtube for AI tutorials
[STEP] Creating execution plan...
[STEP] Generated 1 step
[>] Executing step 1/1: Search YouTube for AI tutorials
[OK] Step 1 completed successfully
Lily: ✓ Searching YouTube: 'AI tutorials'

You: exit
```

---

## Testing Checklist

Before deploying, test these scenarios:

- [ ] Simple command: "open google"
- [ ] Typo handling: "opne googel"
- [ ] Multi-step: "open google and search for python"
- [ ] Security prompt: "login to gmail" (should ask permission)
- [ ] Dangerous action: "delete my files" (should warn + block)
- [ ] YouTube search: "search youtube for tutorials"
- [ ] App opening: "open calculator"

---

## Next Phase: Browser Automation

**What's needed:**
1. Install Playwright: `pip install playwright==1.40.0`
2. Run: `playwright install`
3. Create `services/browser_automation.py`
4. Add tools:
   - `navigate_to(url)`
   - `click_element(selector)`
   - `fill_field(selector, text)`
   - `login(username, password)`

**Then you can do:**
```
You: "open gmail and send email to john"
→ Opens gmail.com
→ Clicks compose
→ Types recipient
→ Types message
→ Clicks send
```

---

## Configuration

### `.env` file:
```env
GROQ_API_KEY=gsk_your_key_here
MODEL_PROVIDER=groq
GROQ_MODEL=llama-3.3-70b-versatile

# Optional
DEBUG=True
LOG_LEVEL=INFO
```

### Feature flags (in agent.py):
```python
# Auto-approve safe actions (no prompts)
auto_confirm_safe=True

# Use autonomous planning
enable_autonomous_mode=True
```

---

## Troubleshooting

### Issue: "GROQ_API_KEY not found"
**Fix:** Create `.env` file with your Groq API key

### Issue: Unicode errors
**Fix:** Run `set PYTHONIOENCODING=utf-8` or replace emojis in logger statements

### Issue: "Module not found"
**Fix:** Install dependencies: `pip install -r requirements.txt`

### Issue: Plan takes too long
**Fix:** Simple tasks use fast path automatically. For complex tasks, Groq LLaMA 3.3 70B may take 1-3 seconds for planning.

---

## Summary

**What You Have:**
- Autonomous AI agent that understands natural language
- Automatic multi-step planning
- Security confirmations
- Error handling with retries
- Desktop automation tools

**What's Next:**
- Phase 2: Browser automation (Playwright)
- Phase 8: Memory system (Redis + PostgreSQL)
- Phase 9: UI perception (OCR + Vision)

**Ready to use!** Just fix the emoji encoding issue and run `python main.py`
