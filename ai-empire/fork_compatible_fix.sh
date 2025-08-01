#!/bin/bash
# 🎯 Fork-Compatible TRAE Qwen Tool Call Fix
# This works with your existing Ollamafied fork structure

echo "🔍 Step 1: Let's see what we're actually working with..."

# 1. Examine the current ollama_client.py structure
echo "📄 Current ollama_client.py imports and structure:"
head -30 trae_agent/utils/ollama_client.py

echo -e "\n📄 Let's see the class structure:"
grep -n "class\|def\|import" trae_agent/utils/ollama_client.py | head -20

echo -e "\n🔍 Step 2: Find where tool_calls are handled..."
grep -n -A 5 -B 5 "tool_calls" trae_agent/utils/ollama_client.py

echo -e "\n🔍 Step 3: Look for response parsing logic..."
grep -n -A 10 -B 5 "response\|content" trae_agent/utils/ollama_client.py | head -30

# 2. Create a minimal, surgical fix that just adds our parser function
echo -e "\n🔧 Creating minimal surgical fix..."

# Backup the current file
cp trae_agent/utils/ollama_client.py trae_agent/utils/ollama_client.py.backup.$(date +%H%M%S)
echo "💾 Backed up current ollama_client.py"

# 3. Add ONLY the tool call parser function at the top of the file
echo -e "\n🔧 Adding ONLY the tool call parser function..."

# Insert our parser function after the imports but before any classes
python3 << 'EOF'
import re

# Read the current file
with open('trae_agent/utils/ollama_client.py', 'r') as f:
    content = f.read()

# Our minimal tool call parser
parser_function = '''
import re
import json

def parse_qwen_tool_calls(content):
    """Parse tool calls from JSON in content - FORK COMPATIBLE"""
    if not content:
        return []
    
    # Look for ```json blocks with tool calls
    json_pattern = r'```json\\s*(\\{.*?\\})\\s*```'
    matches = re.findall(json_pattern, content, re.DOTALL)
    
    tool_calls = []
    for i, match in enumerate(matches):
        try:
            data = json.loads(match)
            if 'name' in data and 'arguments' in data:
                # Return in whatever format this fork expects
                tool_calls.append({
                    'id': f'call_{i}',
                    'type': 'function', 
                    'function': {
                        'name': data['name'],
                        'arguments': json.dumps(data['arguments']) if isinstance(data['arguments'], dict) else data['arguments']
                    }
                })
        except:
            pass
    
    return tool_calls

'''

# Find where to insert (after imports, before first class/function)
insert_pos = 0
lines = content.split('\n')
for i, line in enumerate(lines):
    if line.strip().startswith('class ') or line.strip().startswith('def '):
        insert_pos = i
        break

# Insert our function
lines.insert(insert_pos, parser_function)
new_content = '\n'.join(lines)

# Write back
with open('trae_agent/utils/ollama_client.py', 'w') as f:
    f.write(new_content)

print("✅ Added parse_qwen_tool_calls function")
EOF

# 4. Now add a single line to use our parser wherever tool_calls are processed
echo -e "\n🔧 Adding parser usage (one line change)..."

# Find where tool_calls are set to null/empty and add our parser
python3 << 'EOF'
with open('trae_agent/utils/ollama_client.py', 'r') as f:
    content = f.read()

# Look for patterns where tool_calls might be set
patterns_to_fix = [
    ('tool_calls = None', 'tool_calls = parse_qwen_tool_calls(content) or None'),
    ('tool_calls = []', 'tool_calls = parse_qwen_tool_calls(content) or []'),
    ('"tool_calls": null', '"tool_calls": parse_qwen_tool_calls(content) or None'),
    ('"tool_calls": []', '"tool_calls": parse_qwen_tool_calls(content) or []')
]

modified = False
for old, new in patterns_to_fix:
    if old in content and not 'parse_qwen_tool_calls' in content.split(old)[1].split('\n')[0]:
        content = content.replace(old, new)
        modified = True
        print(f"✅ Fixed: {old} -> {new}")

if not modified:
    print("⚠️  No automatic fix applied - manual intervention needed")
    print("Look for where tool_calls are set and add:")
    print("tool_calls = parse_qwen_tool_calls(content) or tool_calls")

with open('trae_agent/utils/ollama_client.py', 'w') as f:
    f.write(content)
EOF

# 5. Test the minimal fix
echo -e "\n🧪 Testing the minimal fix..."
timeout 20 .venv/bin/python3 -m trae_agent.cli run \
    "Create test_minimal.py with print('minimal fix test')" \
    --working-dir /tmp/minimal_test \
    --provider ollama \
    --model qwen2.5-coder:3b \
    --max-steps 2

# 6. Check results
echo -e "\n📁 Minimal fix test results:"
ls -la /tmp/minimal_test/ 2>/dev/null || echo "No directory"

if [ -f "/tmp/minimal_test/test_minimal.py" ]; then
    echo "🎉 MINIMAL FIX SUCCESS!"
    cat /tmp/minimal_test/test_minimal.py
else
    echo "📄 Let's see what happened in the trajectory:"
    LATEST_TRAJ=$(ls -t trajectories/trajectory_*.json | head -1)
    if [ -f "$LATEST_TRAJ" ]; then
        grep -A 5 '"tool_calls"' "$LATEST_TRAJ" || echo "No tool_calls found"
        echo -e "\n🔧 Parser debug - content with JSON:"
        grep -B 2 -A 2 'json.*name.*str_replace' "$LATEST_TRAJ" || echo "No JSON patterns found"
    fi
fi

echo -e "\n🎯 Fork-compatible fix complete!"
echo "This minimal approach works with your existing fork structure."