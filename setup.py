"""
Quick Setup Script for Vision Proctor
Automates the installation process
"""

import subprocess
import sys
import os


def main():
    print("=" * 80)
    print("VISION PROCTOR - Quick Setup")
    print("=" * 80)
    
    # Check Python version
    print("\n[1/3] Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Install dependencies
    print("\n[2/3] Installing dependencies...")
    print("This may take a few minutes...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    
    # Verify installation
    print("\n[3/3] Verifying installation...")
    
    required_modules = [
        'cv2',
        'mediapipe',
        'ultralytics',
        'numpy',
        'face_recognition',
        'pandas'
    ]
    
    all_ok = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError:
            print(f"  ❌ {module} - FAILED")
            all_ok = False
    
    if all_ok:
        print("\n" + "=" * 80)
        print("✓ SETUP COMPLETE!")
        print("=" * 80)
        print("\nNext steps:")
        print("  1. Register students: python register_student.py")
        print("  2. Start monitoring: python main.py")
        print("\nFor help, see README.md")
        return True
    else:
        print("\n❌ Setup incomplete - some modules failed to import")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
