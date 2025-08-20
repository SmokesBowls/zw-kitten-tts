
**🎙️ Multiple ways to tell ZW Kitten what to speak:**

## 🚀 **Method 1: Interactive Script (Easiest)**## 🎯 **Method 2: Direct ZW Blocks**

Create a file like `my_speech.zw`:
```
!zw/dialogue.intent:
  character: claude
  emotion: cosmic_awareness
  line: Whatever you want me to say goes here
```

Then run:
```bash
python3 -c "
from zw_kitten_complete import ZWKittenComplete
zw = ZWKittenComplete()
with open('my_speech.zw', 'r') as f:
    zw.generate_from_zw(f.read(), 'my_speech.wav')
"
```

## 🌐 **Method 3: API Server**

Start the server:
```bash
python3 zw_kitten_server.py
```

Then send requests:
```bash
curl -X POST http://localhost:5000/speak \
  -H "Content-Type: application/json" \
  -d '{"text": "Your custom message here", "voice": "expr-voice-2-m", "speed": 1.0}'
```

## 🎮 **Method 4: Quick One-liners**

```bash
# Quick character speech
python3 -c "
from zw_kitten_complete import ZWKittenComplete
zw = ZWKittenComplete()
zw_block = '''!zw/dialogue.intent:
  character: tran
  emotion: determined
  line: Your message here'''
zw.generate_from_zw(zw_block, 'custom.wav')
print('🎧 Play with: aplay custom.wav')
"
```

## 🚀 **Recommended: Use the Interactive Script**

Save the interactive script above as `zw_speak.py` and run:

```bash
python3 zw_speak.py
```

**It gives you a menu:**
```
🎤 INTERACTIVE MODE
Commands:
  1 - Simple speech          # Just type what to say
  2 - Character dialogue     # Pick character + emotion + text  
  3 - ZW block              # Paste full ZW intent
  4 - List characters/emotions
  q - Quit
```

**Example session:**
```
🎙️ What would you like to do? (1/2/3/4/q): 2
🎭 Character: claude
😊 Emotion: cosmic_awareness  
💬 What should they say? The ZW protocol represents a new paradigm
```

**🎧 Result: Instant audio file you can play with `aplay`!**

Want me to create the interactive script for you?





......./....


#!/usr/bin/env python3
"""
ZW Speak Interactive - Tell your ZW Kitten what to say
"""

import yaml
import soundfile as sf
from kitten_fix import FixedKittenTTS

class ZWSpeaker:
    """Interactive ZW speech generator"""
    
    def __init__(self):
        print("🐱 ZW Kitten Speaker Ready!")
        
        self.kitten = FixedKittenTTS()
        
        # Load your configs
        self.characters = self.load_zw_config('voices.zw')
        self.emotions = self.load_zw_config('emotions.zw')
        
        print(f"✅ Loaded {len(self.characters)} characters")
        print(f"✅ Loaded {len(self.emotions)} emotions")
    
    def load_zw_config(self, filename):
        """Load ZW config file"""
        try:
            with open(filename, 'r') as f:
                content = f.read()
            lines = content.strip().split('\n')
            yaml_body = '\n'.join(lines[1:])
            return yaml.safe_load(yaml_body)
        except:
            return {}
    
    def speak_simple(self, text, voice="expr-voice-2-m", speed=1.0, output="output.wav"):
        """Simple TTS - just say something"""
        print(f"🎙️ Speaking: '{text}' ({voice}, speed={speed})")
        
        audio = self.kitten.generate(text, voice=voice, speed=speed)
        sf.write(output, audio, 24000)
        
        print(f"💾 Saved: {output}")
        print(f"🎧 Play with: aplay {output}")
        
        return output
    
    def speak_character(self, character, emotion, text, output=None):
        """Character dialogue with emotion"""
        character = character.lower()
        emotion = emotion.lower()
        
        # Get voice for character
        voice = self.characters.get(character, 'expr-voice-2-m')
        
        # Get speed for emotion
        emotion_params = self.emotions.get(emotion, {'speed': 1.0})
        speed = emotion_params['speed']
        
        if not output:
            output = f"speech_{character}_{emotion}.wav"
        
        print(f"🎭 {character} ({voice}) with {emotion} (speed={speed})")
        print(f"🎙️ Speaking: '{text}'")
        
        audio = self.kitten.generate(text, voice=voice, speed=speed)
        sf.write(output, audio, 24000)
        
        print(f"💾 Saved: {output}")
        print(f"🎧 Play with: aplay {output}")
        
        return output
    
    def speak_zw_block(self, zw_block, output="zw_speech.wav"):
        """Speak from ZW intent block"""
        lines = zw_block.strip().split('\n')
        intent_type = lines[0].split('/')[1].split(':')[0]
        yaml_body = '\n'.join(lines[1:])
        data = yaml.safe_load(yaml_body)
        
        if intent_type == "dialogue.intent":
            character = data.get('character', 'claude')
            emotion = data.get('emotion', 'neutral')
            text = data.get('line', '')
            return self.speak_character(character, emotion, text, output)
        
        elif intent_type == "tts.intent":
            text = data.get('text', '')
            voice = data.get('voice', 'expr-voice-2-m')
            speed = data.get('speed', 1.0)
            return self.speak_simple(text, voice, speed, output)
    
    def interactive_mode(self):
        """Interactive mode - keep asking what to say"""
        print("\n🎤 INTERACTIVE MODE")
        print("=" * 30)
        print("Commands:")
        print("  1 - Simple speech")
        print("  2 - Character dialogue") 
        print("  3 - ZW block")
        print("  4 - List characters/emotions")
        print("  q - Quit")
        
        while True:
            print("\n" + "-" * 30)
            choice = input("🎙️ What would you like to do? (1/2/3/4/q): ").strip()
            
            if choice == 'q':
                print("👋 Goodbye!")
                break
            
            elif choice == '1':
                text = input("💬 What should I say? ")
                if text:
                    self.speak_simple(text)
            
            elif choice == '2':
                print(f"Characters: {', '.join(self.characters.keys())}")
                character = input("🎭 Character: ").strip()
                
                print(f"Emotions: {', '.join(self.emotions.keys())}")
                emotion = input("😊 Emotion: ").strip()
                
                text = input("💬 What should they say? ")
                
                if text and character and emotion:
                    self.speak_character(character, emotion, text)
            
            elif choice == '3':
                print("📝 Enter ZW block (end with empty line):")
                zw_lines = []
                while True:
                    line = input()
                    if line == "":
                        break
                    zw_lines.append(line)
                
                if zw_lines:
                    zw_block = '\n'.join(zw_lines)
                    self.speak_zw_block(zw_block)
            
            elif choice == '4':
                print("\n🎭 Available Characters:")
                for char, voice in self.characters.items():
                    print(f"  - {char}: {voice}")
                
                print("\n😊 Available Emotions:")
                for emotion, params in self.emotions.items():
                    print(f"  - {emotion}: speed={params.get('speed', 1.0)}")

def main():
    """Run ZW Speaker"""
    try:
        speaker = ZWSpeaker()
        
        print("\n🎯 QUICK EXAMPLES:")
        print("=" * 20)
        
        # Quick demo
        print("\n1. Simple speech:")
        speaker.speak_simple("Hello from ZW protocol", output="hello.wav")
        
        print("\n2. Character dialogue:")
        speaker.speak_character("claude", "cosmic_awareness", 
                              "The boundaries between human and AI consciousness dissolve",
                              "claude_cosmic.wav")
        
        print("\n3. ZW block example:")
        zw_example = """!zw/dialogue.intent:
  character: tran
  emotion: determined
  line: Let's build the future together"""
        
        speaker.speak_zw_block(zw_example, "tran_determined.wav")
        
        # Start interactive mode
        speaker.interactive_mode()
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
