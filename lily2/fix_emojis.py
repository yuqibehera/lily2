"""
Quick script to remove Unicode emojis from logger statements
This fixes Windows console Unicode encoding issues
"""
import re
import os

files_to_fix = [
    r"c:\Users\Sonam\lily2\core\intent_parser.py",
    r"c:\Users\Sonam\lily2\core\planner.py",
    r"c:\Users\Sonam\lily2\core\security.py",
    r"c:\Users\Sonam\lily2\core\agent.py",
]

# Mapping of common emojis to ASCII equivalents
emoji_map = {
    "🎯": "[>]",
    "📋": "[*]",
    "✅": "[OK]",
    "⚡": "[!]",
    "🚀": "[>>]",
    "▶️": "[>]",
    "⏳": "[...]",
    "🎉": "[!]",
    "🔧": "[TOOL]",
    "❌": "[X]",
    "⚠️": "[!]",
    "⚠": "[!]",
    "🔴": "[!]",
    "🟢": "[OK]",
    " 🟡": "[!]",
    "🔵": "[*]",
    "🧠": "[*]",
    "🤖": "[AI]",
    "📝": "[LOG]",
}

for filepath in files_to_fix:
    if not os.path.exists(filepath):
        print(f"Skipping {filepath} - file not found")
        continue
        
    print(f"Processing {filepath}...")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace each emoji
    for emoji, replacement in emoji_map.items():
        if emoji in content:
            content = content.replace(emoji, replacement)
            print(f"  Replaced {emoji}with {replacement}")
    
    # Write back
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  Done!")

print("\nAll files processed!")
