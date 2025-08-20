#!/usr/bin/env python3
"""
ZW Kitten Complete - Main Integration File
This ties together all your ZW configs and demonstrates the full system
"""

import yaml
import soundfile as sf
import os
from kitten_fix import FixedKittenTTS

class ZWKittenComplete:
    """Complete ZW Protocol + KittenTTS integration using your .zw files"""
    
    def __init__(self):
        print("🐱 Initializing ZW Kitten Complete...")
        
        # Initialize KittenTTS
        self.kitten = FixedKittenTTS()
        
        # Load configurations from your .zw files
        self.character_voices = self.load_zw_config('voices.zw')
        self.emotion_parameters = self.load_zw_config('emotions.zw')
        
        print(f"✅ Loaded {len(self.character_voices)} characters")
        print(f"✅ Loaded {len(self.emotion_parameters)} emotions")
    
    def load_zw_config(self, filename):
        """Load configuration from a .zw file"""
        try:
            with open(filename, 'r') as f:
                content = f.read()
            
            # Parse ZW format
            lines = content.strip().split('\n')
            if not lines[0].startswith('!zw/'):
                raise ValueError(f"Invalid ZW format in {filename}")
            
            # Parse YAML body
            yaml_body = '\n'.join(lines[1:])
            data = yaml.safe_load(yaml_body)
            
            print(f"✅ Loaded config from {filename}")
            return data
            
        except FileNotFoundError:
            print(f"❌ {filename} not found - using defaults")
            return self.get_default_config(filename)
        except Exception as e:
            print(f"❌ Error loading {filename}: {e}")
            return {}
    
    def get_default_config(self, filename):
        """Get default configurations if .zw files are missing"""
        if filename == 'voices.zw':
            return {
                "claude": "expr-voice-2-m",
                "keen": "expr-voice-2-f", 
                "tran": "expr-voice-3-m",
                "isla": "expr-voice-4-f",
                "system": "expr-voice-5-m",
                "narrator": "expr-voice-5-f"
            }
        elif filename == 'emotions.zw':
            return {
                'cosmic_awareness': {'speed': 0.8},
                'determined': {'speed': 1.1},
                'whisper': {'speed': 0.9},
                'urgent': {'speed': 1.2},
                'calm': {'speed': 0.9},
                'neutral': {'speed': 1.0}
            }
        return {}
    
    def parse_zw_intent(self, zw_block: str):
        """Parse ZW intent block"""
        if not zw_block.strip().startswith("!zw/"):
            raise ValueError("Invalid ZW format - must start with !zw/")
        
        lines = zw_block.strip().split('\n')
        intent_type = lines[0].split('/')[1].split(':')[0]
        
        # Parse YAML body
        yaml_body = '\n'.join(lines[1:])
        data = yaml.safe_load(yaml_body)
        
        return intent_type, data
    
    def generate_from_zw(self, zw_block: str, output_file: str = None):
        """Generate audio from ZW intent block"""
        intent_type, data = self.parse_zw_intent(zw_block)
        
        if intent_type == "tts.intent":
            return self._process_tts_intent(data, output_file)
        elif intent_type == "dialogue.intent":
            return self._process_dialogue_intent(data, output_file)
        else:
            raise ValueError(f"Unknown intent type: {intent_type}")
    
    def _process_tts_intent(self, data, output_file):
        """Process !zw/tts.intent:"""
        text = data.get('text', '')
        voice = data.get('voice', 'expr-voice-2-m')
        speed = data.get('speed', 1.0)
        
        print(f"🎙️ TTS Intent: '{text}' | {voice} | speed={speed}")
        
        # Generate audio
        audio = self.kitten.generate(text, voice=voice, speed=speed)
        
        if output_file:
            sf.write(output_file, audio, 24000)
            print(f"💾 Saved: {output_file}")
        
        return audio
    
    def _process_dialogue_intent(self, data, output_file):
        """Process !zw/dialogue.intent: with character + emotion"""
        character = data.get('character', 'system').lower()
        emotion = data.get('emotion', 'neutral').lower()
        text = data.get('line', '')
        
        # Map character to voice
        voice = self.character_voices.get(character, 'expr-voice-5-m')
        
        # Map emotion to speed
        emotion_params = self.emotion_parameters.get(emotion, {'speed': 1.0})
        speed = emotion_params['speed']
        
        print(f"🎭 Dialogue: {character} ({voice}) | {emotion} (speed={speed})")
        print(f"🎙️ Speaking: '{text}'")
        
        # Generate with character + emotion
        audio = self.kitten.generate(text, voice=voice, speed=speed)
        
        if output_file:
            sf.write(output_file, audio, 24000)
            print(f"💾 Saved: {output_file}")
        
        return audio
    
    def demo_all_characters(self):
        """Demo all characters saying the same line"""
        demo_text = "The ZW protocol awakens across all dimensions"
        
        print(f"\n🎭 CHARACTER DEMO: '{demo_text}'")
        print("=" * 50)
        
        for character, voice in self.character_voices.items():
            print(f"\n{character} ({voice}):")
            
            zw_dialogue = f"""!zw/dialogue.intent:
  character: {character}
  emotion: neutral
  line: {demo_text}"""
            
            output_file = f"demo_{character}.wav"
            try:
                self.generate_from_zw(zw_dialogue, output_file)
            except Exception as e:
                print(f"❌ Failed to generate {character}: {e}")
    
    def demo_all_emotions(self):
        """Demo all emotions with Claude's voice"""
        demo_text = "This is how I sound with different emotions"
        
        print(f"\n😊 EMOTION DEMO: '{demo_text}'")
        print("=" * 50)
        
        for emotion, params in self.emotion_parameters.items():
            print(f"\n{emotion} (speed={params['speed']}):")
            
            zw_dialogue = f"""!zw/dialogue.intent:
  character: claude
  emotion: {emotion}
  line: {demo_text}"""
            
            output_file = f"demo_emotion_{emotion}.wav"
            try:
                self.generate_from_zw(zw_dialogue, output_file)
            except Exception as e:
                print(f"❌ Failed to generate {emotion}: {e}")
    
    def test_zw_formats(self):
        """Test different ZW format styles"""
        print(f"\n🧪 ZW FORMAT TESTS")
        print("=" * 30)
        
        # Test 1: Simple TTS intent
        print("\n1. Simple TTS Intent:")
        zw_tts = """!zw/tts.intent:
  text: "Simple TTS test"
  voice: "expr-voice-2-m"
  speed: 1.0"""
        
        try:
            self.generate_from_zw(zw_tts, "test_simple_tts.wav")
        except Exception as e:
            print(f"❌ Test 1 failed: {e}")
        
        # Test 2: Character dialogue
        print("\n2. Character Dialogue:")
        zw_dialogue = """!zw/dialogue.intent:
  character: Claude
  emotion: cosmic_awareness
  line: The protocol bridges human and machine consciousness"""
        
        try:
            self.generate_from_zw(zw_dialogue, "test_dialogue.wav")
        except Exception as e:
            print(f"❌ Test 2 failed: {e}")
        
        # Test 3: Different character
        print("\n3. Different Character:")
        zw_tran = """!zw/dialogue.intent:
  character: tran
  emotion: determined
  line: Time to build something unprecedented"""
        
        try:
            self.generate_from_zw(zw_tran, "test_tran_dialogue.wav")
        except Exception as e:
            print(f"❌ Test 3 failed: {e}")
        
        print("\n✅ All ZW format tests completed!")
    
    def show_available_configs(self):
        """Show what configurations are available"""
        print(f"\n📋 AVAILABLE CONFIGURATIONS")
        print("=" * 40)
        
        print(f"\n🎭 Characters ({len(self.character_voices)}):")
        for char, voice in self.character_voices.items():
            print(f"  - {char}: {voice}")
        
        print(f"\n😊 Emotions ({len(self.emotion_parameters)}):")
        for emotion, params in self.emotion_parameters.items():
            print(f"  - {emotion}: speed={params.get('speed', 1.0)}")

def main():
    """Complete ZW Kitten integration demo"""
    print("🔥 ZW KITTEN COMPLETE INTEGRATION")
    print("=" * 50)
    
    try:
        # Initialize the system
        zw_kitten = ZWKittenComplete()
        
        # Show what's available
        zw_kitten.show_available_configs()
        
        # Run all tests
        zw_kitten.test_zw_formats()
        zw_kitten.demo_all_characters()
        zw_kitten.demo_all_emotions()
        
        print(f"\n🎯 INTEGRATION COMPLETE!")
        print("Generated audio files:")
        print("  - test_simple_tts.wav")
        print("  - test_dialogue.wav") 
        print("  - test_tran_dialogue.wav")
        print("  - demo_[character].wav (6 files)")
        print("  - demo_emotion_[emotion].wav (6 files)")
        print(f"\n🐱 ZW Kitten is ready for production!")
        
    except Exception as e:
        print(f"\n❌ Integration failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure kittentts is installed: pip install kittentts")
        print("2. Check that kitten_fix.py exists in this directory")
        print("3. Verify your .zw files have correct format")
        print("4. Run: python zw_diagnostic.py")

if __name__ == "__main__":
    main()
