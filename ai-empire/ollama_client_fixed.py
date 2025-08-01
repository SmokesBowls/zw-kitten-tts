import asyncio
import json
import re
from typing import Any, Dict, List, Optional, Tuple, Union
import httpx

# Import what actually exists in your fork
from ..tools.base import ToolCall, ToolResult
# Check what base class other clients use
# from .some_base_class import BaseClass  # We'll figure this out

def parse_qwen_tool_calls(content: str) -> List[Dict[str, Any]]:
    """Parse tool calls from Qwen's JSON content format"""
    if not content:
        return []
    
    tool_calls = []
    
    # Look for ```json blocks - but handle the malformed JSON from qwen
    json_pattern = r'```json\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, content, re.DOTALL)
    
    for i, match in enumerate(matches):
        try:
            # Clean up the JSON - qwen sometimes returns malformed JSON
            cleaned_match = match.strip()
            
            # Try to parse as JSON
            data = json.loads(cleaned_match)
            if 'name' in data and 'arguments' in data:
                tool_calls.append({
                    'id': f'call_{i}',
                    'type': 'function',
                    'function': {
                        'name': data['name'],
                        'arguments': json.dumps(data['arguments']) if isinstance(data['arguments'], dict) else str(data['arguments'])
                    }
                })
                print(f"🔧 Parsed Qwen tool call: {data['name']}")
        except Exception as e:
            print(f"⚠️ Failed to parse JSON: {e}")
            print(f"Raw content: {match[:100]}...")
            continue
    
    return tool_calls

# We'll add the class definition after we know what base class to use
