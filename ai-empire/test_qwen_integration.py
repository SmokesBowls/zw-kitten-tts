#!/usr/bin/env python3
"""
Test script to verify Qwen + TRAE integration with our parser
"""
import sys
sys.path.append('.')

# Our working parser
import json
import re

def parse_qwen_tool_calls(content: str):
    """Parse tool calls from Qwen model's JSON content format"""
    if not content:
        return []
    
    tool_calls = []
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
                print(f"🔧 Parsed: {data['name']}")
        except:
            continue
    
    return tool_calls

# Test with actual Qwen response
test_content = '''```json
{
  "name": "str_replace_based_edit_tool",
  "arguments": {
    "command": "create",
    "path": "hello_qwen.py",
    "file_text": "print('Qwen + TRAE Success!')"
  }
}
```'''

result = parse_qwen_tool_calls(test_content)
print("🎯 Parser result:", result)

if result:
    print("✅ Our parser works! Now we need to inject it into TRAE...")
else:
    print("❌ Parser failed")
