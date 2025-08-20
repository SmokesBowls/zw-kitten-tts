#!/usr/bin/env python3
"""
KittenTTS Truncation Fix - Corrected Version
"""

import numpy as np
import soundfile as sf
from kittentts.get_model import KittenTTS
from kittentts.onnx_model import KittenTTS_1_Onnx

class FixedKittenTTS_1_Onnx(KittenTTS_1_Onnx):
    """Fixed version without arbitrary audio trimming"""
    
    def generate(self, text: str, voice: str = "expr-voice-5-m", speed: float = 1.0) -> np.ndarray:
        """Generate without the truncation bug"""
        onnx_inputs = self._prepare_inputs(text, voice, speed)
        outputs = self.session.run(None, onnx_inputs)
        
        # FIXED: No arbitrary trimming - return full audio
        audio = outputs[0]
        return audio

class FixedKittenTTS:
    """Simplified fix that monkey-patches the generate method"""
    
    def __init__(self):
        self.kitten = KittenTTS()
        # Monkey patch the broken generate method
        self.kitten.model.generate = FixedKittenTTS_1_Onnx.generate.__get__(self.kitten.model, KittenTTS_1_Onnx)
    
    def generate(self, text, voice="expr-voice-2-m", speed=1.0):
        return self.kitten.generate(text, voice=voice, speed=speed)

if __name__ == "__main__":
    print("🔧 Testing KittenTTS truncation fix...")
    
    tts = FixedKittenTTS()
    
    test_text = "The ZW protocol awakens across all dimensions"
    print(f"🎙️ Generating: '{test_text}'")
    
    audio = tts.generate(test_text, voice="expr-voice-2-m")
    sf.write("kitten_fixed_test.wav", audio, 24000)
    
    print(f"✅ Generated {len(audio)} samples to kitten_fixed_test.wav")
    print("🎧 Check if the audio is complete now!")
