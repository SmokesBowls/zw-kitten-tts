import re
import json

def parse_tool_calls_from_content(content):
    """Parse tool calls from JSON blocks in content for qwen models"""
    if not content:
        return []
    
    # Look for JSON blocks in content
    json_pattern = r'```json\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, content, re.DOTALL)
    
    tool_calls = []
    for match in matches:
        try:
            tool_data = json.loads(match)
            if 'name' in tool_data and 'arguments' in tool_data:
                # Convert to TRAE's expected format
                tool_calls.append({
                    'id': f'call_{len(tool_calls)}',
                    'type': 'function',
                    'function': {
                        'name': tool_data['name'],
                        'arguments': json.dumps(tool_data['arguments'])
                    }
                })
        except json.JSONDecodeError:
            continue
    
    return tool_calls

# Test the function
content = '''```json
{"name": "str_replace_based_edit_tool", "arguments": {"command": "create", "path": "hello.py"}}
```'''

print("Testing JSON parser:")
print(parse_tool_calls_from_content(content))
