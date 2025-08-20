#!/usr/bin/env python3
"""
ZW Diagnostic - Check what's missing from your setup
"""

import os
import importlib.util

def check_file_exists(filename, description):
    """Check if a file exists"""
    exists = os.path.exists(filename)
    status = "✅" if exists else "❌"
    print(f"{status} {filename} - {description}")
    return exists

def check_python_import(module_name, description):
    """Check if a Python module can be imported"""
    try:
        __import__(module_name)
        print(f"✅ {module_name} - {description}")
        return True
    except ImportError:
        print(f"❌ {module_name} - {description}")
        return False

def check_zw_file_content(filename):
    """Check if ZW file has valid content"""
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                content = f.read().strip()
            
            if content.startswith('!zw/'):
                print(f"  ✅ {filename} has valid ZW format")
                print(f"     Intent: {content.split('\\n')[0]}")
                return True
            else:
                print(f"  ❌ {filename} missing !zw/ header")
                return False
        except Exception as e:
            print(f"  ❌ {filename} read error: {e}")
            return False
    return False

def main():
    """Diagnose ZW setup"""
    print("🔍 ZW KITTEN DIAGNOSTIC")
    print("=" * 50)
    
    print("\\n1. Checking ZW Config Files:")
    zw_files = ['voices.zw', 'emotions.zw', 'server.zw', 'requirements.zw', 'kitten.zw']
    zw_files_found = 0
    
    for zw_file in zw_files:
        if check_file_exists(zw_file, f"ZW config file"):
            if check_zw_file_content(zw_file):
                zw_files_found += 1
    
    print("\\n2. Checking Python Dependencies:")
    deps = [
        ('yaml', 'YAML parsing'),
        ('soundfile', 'Audio file I/O'), 
        ('numpy', 'Audio processing'),
        ('kittentts', 'TTS engine')
    ]
    
    deps_ok = 0
    for module, desc in deps:
        if check_python_import(module, desc):
            deps_ok += 1
    
    print("\\n3. Checking Core Python Files:")
    py_files = [
        ('kitten_fix.py', 'KittenTTS truncation fix'),
        ('zw_kitten_complete.py', 'Main ZW integration'),
        ('zw_processor.py', 'ZW file processor'),
        ('zw_kitten_server.py', 'FastAPI server')
    ]
    
    py_files_found = 0
    for py_file, desc in py_files:
        if check_file_exists(py_file, desc):
            py_files_found += 1
    
    print("\\n4. Checking Generated Files:")
    generated_files = [
        ('generated_voices.py', 'Generated voice config'),
        ('generated_emotions.py', 'Generated emotion config'),
        ('generated_requirements.txt', 'Generated requirements')
    ]
    
    for gen_file, desc in generated_files:
        check_file_exists(gen_file, desc)
    
    print("\\n📊 DIAGNOSTIC SUMMARY:")
    print("=" * 30)
    print(f"ZW Config Files: {zw_files_found}/{len(zw_files)}")
    print(f"Python Dependencies: {deps_ok}/{len(deps)}")  
    print(f"Core Python Files: {py_files_found}/{len(py_files)}")
    
    print("\\n🎯 WHAT YOU NEED TO DO:")
    print("=" * 30)
    
    if zw_files_found < len(zw_files):
        print("❌ Missing ZW config files - create them with !zw/ headers")
    
    if deps_ok < len(deps):
        print("❌ Install missing dependencies:")
        print("   pip install kittentts soundfile pyyaml numpy")
    
    if py_files_found == 0:
        print("❌ Missing ALL Python integration files!")
        print("   You need to create:")
        print("   - zw_processor.py (to read your .zw files)")
        print("   - kitten_fix.py (KittenTTS fix)")
        print("   - zw_kitten_complete.py (main integration)")
    
    if py_files_found < len(py_files):
        print("❌ Missing some Python files - check the artifacts from our conversation")
    
    # Check if we can actually process ZW files
    if zw_files_found > 0 and 'zw_processor.py' in [f[0] for f in py_files if os.path.exists(f[0])]:
        print("\\n🚀 TRY RUNNING:")
        print("   python zw_processor.py  # Process your .zw files")
        print("   python zw_kitten_complete.py  # Full integration test")
    else:
        print("\\n🔧 CREATE MISSING FILES FIRST")
    
    print("\\n" + "=" * 50)

if __name__ == "__main__":
    main()
