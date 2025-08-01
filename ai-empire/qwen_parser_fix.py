#!/usr/bin/env python3
"""
Qwen tool call parser that actually works
"""
import json
import re
import sys
import os

def parse_qwen_tool_calls(content):
    """Parse tool calls from Qwen's JSON content"""
    if not content:
        return []
    
    tool_calls = []
    
    # Look for ```json blocks
    json_pattern = r'```json\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, content, re.DOTALL)
    
    for i, match in enumerate(matches):
        try:
            data = json.loads(match)
            if 'name' in data and 'arguments' in data:
                tool_calls.append({
                    'id': f'call_{i}',
                    'type': 'function',
                    'function': {
                        'name': data['name'],
                        'arguments': json.dumps(data['arguments']) if isinstance(data['arguments'], dict) else data['arguments']
                    }
                })
                print(f"🔧 Parsed tool call: {data['name']}")
        except Exception as e:
            print(f"⚠️ Parse error: {e}")
    
    return tool_calls

# Test with the actual content from your trajectory
test_content = '''```json
{
  "name": "cat",
  "arguments": {
    "-n",
    "/tmp/quick_test/hello.py"
  }
}
```'''

print("🧪 Testing with actual trajectory content:")
result = parse_qwen_tool_calls(test_content)
print(f"✅ Parser result: {result}")

if result:
    print("🎉 Parser works with actual qwen output!")
else:
    print("❌ Parser failed")
