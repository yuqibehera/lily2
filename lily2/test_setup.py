#!/usr/bin/env python3
"""
Test Script - Verify Installation and Configuration
Run this before starting the assistant to check everything is set up correctly
"""
import sys
import os


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ required. Current:", sys.version)
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies...")
    required = [
        'fastapi', 'uvicorn', 'websockets', 'dotenv',
        'elevenlabs', 'requests', 'pyaudio', 'pydub',
        'aiohttp', 'pydantic', 'colorlog'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT FOUND")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


def check_env_file():
    """Check if .env file exists and has required variables"""
    print("\nChecking environment configuration...")
    
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("Create .env file from .env.example and add your API keys")
        return False
    
    print("✅ .env file exists")
    
    # Try to load and check required variables
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['ELEVEN_LABS_API_KEY', 'ELEVEN_LABS_AGENT_ID']
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith('your_'):
            print(f"❌ {var} - NOT SET")
            missing_vars.append(var)
        else:
            print(f"✅ {var} - SET")
    
    if missing_vars:
        print(f"\n❌ Configure these variables in .env: {', '.join(missing_vars)}")
        return False
    
    return True


def check_audio():
    """Check if audio devices are available"""
    print("\nChecking audio devices...")
    
    try:
        import pyaudio
        p = pyaudio.PyAudio()
        
        # Check input devices
        input_devices = []
        output_devices = []
        
        for i in range(p.get_device_count()):
            info = p.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                input_devices.append(info['name'])
            if info['maxOutputChannels'] > 0:
                output_devices.append(info['name'])
        
        if input_devices:
            print(f"✅ Found {len(input_devices)} input device(s)")
        else:
            print("❌ No input devices found")
            return False
        
        if output_devices:
            print(f"✅ Found {len(output_devices)} output device(s)")
        else:
            print("❌ No output devices found")
            return False
        
        p.terminate()
        return True
        
    except Exception as e:
        print(f"❌ Error checking audio: {e}")
        return False


def check_directories():
    """Ensure required directories exist"""
    print("\nChecking directories...")
    
    dirs = ['logs']
    for dir_name in dirs:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
            print(f"✅ Created {dir_name}/ directory")
        else:
            print(f"✅ {dir_name}/ directory exists")
    
    return True


def main():
    """Run all checks"""
    print("=" * 60)
    print("JARVIS VOICE ASSISTANT - SETUP VERIFICATION")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Variables", check_env_file),
        ("Audio Devices", check_audio),
        ("Directories", check_directories),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error in {name} check: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! You're ready to start the assistant.")
        print("\nRun one of these commands:")
        print("  python main.py      (API server mode)")
        print("  python run_cli.py   (CLI mode)")
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
