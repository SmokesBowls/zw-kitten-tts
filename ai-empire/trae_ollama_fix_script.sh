#!/bin/bash
# 🎯 TRAE Ollama Client Fix - Parse JSON tool calls from content

echo "🔧 Applying TRAE Ollama client fix for qwen2.5-coder:3b..."

# 1. Backup the original file
cp trae_agent/utils/ollama_client.py trae_agent/utils/ollama_client.py.backup
echo "💾 Backed up original ollama_client.py"

# 2. Create the fixed version
cat > trae_agent/utils/ollama_client.py << 'EOF'
import asyncio
import json
import re
from typing import Any, Dict, List, Optional, Tuple, Union

import httpx

from ..agent_utils import get_model_provider_from_name, get_provider_api_key_from_name
from ..interfaces import LLMResponseContent, ToolCall
from .llm_basics import BaseLLM, ChatMessage, ToolChoice, ToolDefinition


def parse_tool_calls_from_content(content: str) -> List[Dict[str, Any]]:
    """Parse tool calls from JSON blocks in content for qwen models"""
    if not content:
        return []
    
    tool_calls = []
    
    # Pattern 1: Look for ```json blocks
    json_pattern = r'```json\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, content, re.DOTALL)
    
    # Pattern 2: Look for plain JSON without code blocks
    if not matches:
        try:
            # Try to parse the entire content as JSON
            tool_data = json.loads(content.strip())
            if isinstance(tool_data, dict) and 'name' in tool_data:
                matches = [content.strip()]
        except:
            pass
    
    # Pattern 3: Look for JSON-like structures
    if not matches:
        json_like_pattern = r'\{\s*"name":\s*"[^"]+",.*?\}'
        matches = re.findall(json_like_pattern, content, re.DOTALL)
    
    for i, match in enumerate(matches):
        try:
            tool_data = json.loads(match)
            if 'name' in tool_data and 'arguments' in tool_data:
                # Convert to TRAE's expected format
                tool_calls.append({
                    'id': f'call_{i}',
                    'type': 'function',
                    'function': {
                        'name': tool_data['name'],
                        'arguments': json.dumps(tool_data['arguments']) if isinstance(tool_data['arguments'], dict) else tool_data['arguments']
                    }
                })
        except json.JSONDecodeError:
            continue
    
    return tool_calls


class OllamaLLM(BaseLLM):
    def __init__(
        self,
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 8192,
        use_v1: bool = True,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.use_v1 = use_v1
        self.api_key = api_key or "ollama"
        self.base_url = base_url or "http://localhost:11434"
        
        if self.use_v1 and not self.base_url.endswith("/v1"):
            self.base_url = self.base_url.rstrip("/") + "/v1"

    async def call_llm(
        self,
        messages: List[ChatMessage],
        tools: Optional[List[ToolDefinition]] = None,
        tool_choice: Optional[ToolChoice] = None,
        **kwargs
    ) -> LLMResponseContent:
        """Call Ollama API with tool support"""
        
        # Prepare messages
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Prepare request
        request_data = {
            "model": self.model,
            "messages": formatted_messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": False
        }
        
        # Add tools if provided
        if tools:
            formatted_tools = []
            for tool in tools:
                formatted_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.parameters
                    }
                })
            request_data["tools"] = formatted_tools
            
            if tool_choice and tool_choice != "auto":
                request_data["tool_choice"] = tool_choice
        
        # Make the API call
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json=request_data
            )
            response.raise_for_status()
            
        result = response.json()
        
        # Extract response
        if "choices" in result and len(result["choices"]) > 0:
            choice = result["choices"][0]
            message = choice["message"]
            
            content = message.get("content", "")
            tool_calls = message.get("tool_calls", [])
            
            # CRITICAL FIX: Parse tool calls from content if none found
            if not tool_calls and content and tools:
                parsed_tool_calls = parse_tool_calls_from_content(content)
                if parsed_tool_calls:
                    tool_calls = parsed_tool_calls
                    print(f"🔧 Parsed {len(tool_calls)} tool calls from content")
            
            # Convert tool calls to ToolCall objects
            converted_tool_calls = []
            if tool_calls:
                for tc in tool_calls:
                    if isinstance(tc, dict) and "function" in tc:
                        converted_tool_calls.append(ToolCall(
                            id=tc.get("id", "call_0"),
                            name=tc["function"]["name"],
                            arguments=tc["function"]["arguments"]
                        ))
            
            return LLMResponseContent(
                content=content,
                tool_calls=converted_tool_calls if converted_tool_calls else None
            )
        
        raise Exception(f"Unexpected response format: {result}")
EOF

echo "✅ Applied tool call parsing fix to ollama_client.py"

# 3. Test the fix
echo "🧪 Testing TRAE with the fix..."
timeout 30 .venv/bin/python3 -m trae_agent.cli run \
    "Create a Python file named hello_fixed.py with content: print('Hello TRAE Fixed!')" \
    --working-dir /tmp/trae_fixed_test \
    --provider ollama \
    --model qwen2.5-coder:3b \
    --max-steps 3

# 4. Check results
echo "📁 Fixed test results:"
ls -la /tmp/trae_fixed_test/ 2>/dev/null || echo "No directory created"

if [ -f "/tmp/trae_fixed_test/hello_fixed.py" ]; then
    echo "🎉 SUCCESS! File created with fix:"
    cat /tmp/trae_fixed_test/hello_fixed.py
    echo ""
    echo "✅ TRAE + qwen2.5-coder:3b is now working!"
else
    echo "❌ Still not working, checking latest trajectory..."
    LATEST_TRAJ=$(ls -t trajectories/trajectory_*.json | head -1)
    if [ -f "$LATEST_TRAJ" ]; then
        echo "📄 Tool calls in latest trajectory:"
        grep -A 5 '"tool_calls"' "$LATEST_TRAJ" || echo "No tool_calls found"
        
        echo "📄 Content with tool calls:"
        grep -A 10 '"content".*json' "$LATEST_TRAJ" | head -15
    fi
fi

echo "🎯 Fix complete!"