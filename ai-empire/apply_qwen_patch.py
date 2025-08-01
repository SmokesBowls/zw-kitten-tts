#!/usr/bin/env python3
"""
Apply Qwen parser patch to TRAE
"""
import sys
import os
sys.path.append('.')

# Our parser function
import json
import re

def parse_qwen_tool_calls(content):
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
                print(f"🔧 Qwen patch parsed: {data['name']}")
        except:
            continue
    return tool_calls

# Try to patch the ollama client
try:
    from trae_agent.utils.ollama_client import OllamaClient
    print("✅ Successfully imported OllamaClient")
    
    # Store original method
    original_call_llm = OllamaClient.call_llm
    
    async def patched_call_llm(self, messages, tools=None, tool_choice=None, **kwargs):
        # Call original method
        response = await original_call_llm(self, messages, tools, tool_choice, **kwargs)
        
        # If we have content and tools, parse with our Qwen parser
        if hasattr(response, 'content') and response.content and tools:
            qwen_tool_calls = parse_qwen_tool_calls(response.content)
            if qwen_tool_calls:
                # Add tool calls to response
                response.tool_calls = qwen_tool_calls
                print(f"🎯 Qwen patch: Added {len(qwen_tool_calls)} tool calls")
        
        return response
    
    # Apply patch
    OllamaClient.call_llm = patched_call_llm
    print("✅ Qwen patch applied successfully")
    
except Exception as e:
    print(f"❌ Patch failed: {e}")
    import traceback
    traceback.print_exc()
