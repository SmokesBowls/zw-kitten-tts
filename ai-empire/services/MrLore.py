#!/usr/bin/env python3
from flask import Flask, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from VirtQueueManager import EmpireAllocator
except:
    # Fallback if import fails
    class EmpireAllocator:
        def __init__(self, max_memory_mb=512):
            self.max_memory_mb = max_memory_mb
        def get_pressure_report(self):
            return {"memory_pressure": 0.1, "total_allocations": 0}

app = Flask(__name__)

class MrLoreService:
    def __init__(self):
        self.allocator = EmpireAllocator(max_memory_mb=512)
        self.knowledge_base = {
            "dragons": "Ancient wyrms that guard the flows of knowledge across realms.",
            "energy_streams": "Akashic currents carrying memories and possibilities through time.",
            "temples": "Sacred nexuses where reality anchors maintain timeline stability.",
            "crystals": "Resonant stones that amplify consciousness and store cosmic memories."
        }
        
    def get_lore(self, topic: str) -> dict:
        lore_text = self.knowledge_base.get(
            topic.lower(), 
            f"The archives whisper of {topic}, but the knowledge remains sealed..."
        )
        
        return {
            "topic": topic,
            "lore": lore_text,
            "wisdom_level": "intermediate",
            "source": "ancient_archives",
            "zw_format": f"""ZW-LORE-RESPONSE:
  TOPIC: "{topic}"
  LORE_CONTENT: "{lore_text}"
  WISDOM_LEVEL: "intermediate"
  SOURCE: "ancient_archives"
  CONFIDENCE: 0.89"""
        }

mr_lore = MrLoreService()

@app.route('/')
def home():
    return "🧠 MrLore - Keeper of Ancient Wisdom 🧠"

@app.route('/health')
def health():
    return "OK", 200

@app.route('/lore')
def get_all_topics():
    return jsonify({
        "available_topics": list(mr_lore.knowledge_base.keys()),
        "service": "MrLore",
        "status": "active"
    })

@app.route('/lore/<topic>')
def get_lore(topic):
    lore_response = mr_lore.get_lore(topic)
    return jsonify(lore_response)

@app.route('/memory/status')
def memory_status():
    pressure_report = mr_lore.allocator.get_pressure_report()
    return jsonify({
        "memory_pressure": pressure_report,
        "service": "MrLore"
    })

if __name__ == '__main__':
    print("🧠 Starting MrLore Service...")
    app.run(host='0.0.0.0', port=8001)
