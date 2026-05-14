#!/usr/bin/env python3
"""
Setup Validation Script for DualMind Orchestrator
Checks all prerequisites before running the application
"""

import os
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        return False, f"Python 3.8+ required, found {version.major}.{version.minor}"
    return True, f"Python {version.major}.{version.minor}.{version.micro}"


def check_dependencies():
    """Check if all required Python packages are installed"""
    required_packages = {
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'requests': 'requests',
        'streamlit': 'streamlit',
        'transformers': 'transformers',
        'wikipedia': 'wikipedia',
        'duckduckgo_search': 'duckduckgo-search',
        'dotenv': 'python-dotenv',
        'PyPDF2': 'PyPDF2',
        'pdfplumber': 'pdfplumber',
        'gradio': 'gradio',
        'openai': 'openai',
        'bs4': 'beautifulsoup4',
        'matplotlib': 'matplotlib',
        'pandas': 'pandas',
        'fpdf': 'fpdf',
        'flask': 'flask'
    }
    
    missing = []
    installed = []
    
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            installed.append(package_name)
        except ImportError:
            missing.append(package_name)
    
    return missing, installed


def check_env_file():
    """Check if .env file exists and has required keys"""
    env_path = Path('.env')
    
    if not env_path.exists():
        return False, ".env file not found"
    
    required_keys = ['OPENROUTER_API_KEY']
    missing_keys = []
    empty_keys = []
    
    with open(env_path, 'r') as f:
        content = f.read()
        
    for key in required_keys:
        if key not in content:
            missing_keys.append(key)
        elif f"{key}=" in content:
            # Check if value is empty or placeholder
            for line in content.split('\n'):
                if line.strip().startswith(f"{key}="):
                    value = line.split('=', 1)[1].strip()
                    # Remove comments
                    value = value.split('#')[0].strip()
                    if not value or value == 'your_openrouter_api_key_here':
                        empty_keys.append(key)
    
    if missing_keys:
        return False, f"Missing keys: {', '.join(missing_keys)}"
    if empty_keys:
        return False, f"Empty/placeholder keys: {', '.join(empty_keys)}"
    
    return True, "All required API keys configured"


def check_directories():
    """Check if required directories exist"""
    required_dirs = ['tools', 'logs', 'frontend']
    missing = []
    
    for dir_name in required_dirs:
        if not Path(dir_name).exists():
            missing.append(dir_name)
    
    return missing


def check_node_npm():
    """Check if Node.js and npm are installed"""
    try:
        node_result = subprocess.run(['node', '--version'], 
                                    capture_output=True, text=True, timeout=5)
        node_version = node_result.stdout.strip()
        
        npm_result = subprocess.run(['npm', '--version'], 
                                   capture_output=True, text=True, timeout=5)
        npm_version = npm_result.stdout.strip()
        
        return True, f"Node {node_version}, npm {npm_version}"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False, "Node.js/npm not found"


def check_frontend_dependencies():
    """Check if frontend node_modules exists"""
    node_modules = Path('frontend/node_modules')
    package_json = Path('frontend/package.json')
    
    if not package_json.exists():
        return False, "frontend/package.json not found"
    
    if not node_modules.exists():
        return False, "node_modules not installed (run 'npm install' in frontend/)"
    
    return True, "Frontend dependencies installed"


def main():
    """Run all validation checks"""
    print("=" * 60)
    print("DualMind Orchestrator - Setup Validation")
    print("=" * 60)
    print()
    
    all_passed = True
    
    # Check Python version
    print("🐍 Checking Python version...")
    passed, message = check_python_version()
    print(f"   {'✅' if passed else '❌'} {message}")
    if not passed:
        all_passed = False
    print()
    
    # Check Python dependencies
    print("📦 Checking Python dependencies...")
    missing, installed = check_dependencies()
    
    if missing:
        print(f"   ❌ Missing {len(missing)} package(s):")
        for pkg in missing:
            print(f"      • {pkg}")
        print()
        print("   To install missing packages, run:")
        print(f"   pip install {' '.join(missing)}")
        all_passed = False
    else:
        print(f"   ✅ All {len(installed)} required packages installed")
    print()
    
    # Check .env file
    print("🔑 Checking API keys configuration...")
    passed, message = check_env_file()
    print(f"   {'✅' if passed else '❌'} {message}")
    if not passed:
        print("   ⚠️  Get your API key from: https://openrouter.ai/")
        print("   ⚠️  Edit .env file and add your OPENROUTER_API_KEY")
        all_passed = False
    print()
    
    # Check directories
    print("📁 Checking required directories...")
    missing_dirs = check_directories()
    if missing_dirs:
        print(f"   ❌ Missing directories: {', '.join(missing_dirs)}")
        all_passed = False
    else:
        print("   ✅ All required directories exist")
    print()
    
    # Check Node.js/npm
    print("🟢 Checking Node.js and npm...")
    passed, message = check_node_npm()
    print(f"   {'✅' if passed else '❌'} {message}")
    if not passed:
        print("   ⚠️  Install Node.js 18+ from: https://nodejs.org/")
        all_passed = False
    print()
    
    # Check frontend dependencies
    print("🎨 Checking frontend dependencies...")
    passed, message = check_frontend_dependencies()
    print(f"   {'✅' if passed else '❌'} {message}")
    if not passed:
        print("   ⚠️  Run 'npm install' in the frontend/ directory")
        all_passed = False
    print()
    
    # Final summary
    print("=" * 60)
    if all_passed:
        print("✅ All checks passed! You're ready to run DualMind.")
        print()
        print("To start the application:")
        print("  Backend:  .\\start_backend.ps1")
        print("  Frontend: .\\start_frontend.ps1")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print()
        print("Quick fix commands:")
        if missing:
            print(f"  pip install {' '.join(missing)}")
        if not check_frontend_dependencies()[0]:
            print("  cd frontend && npm install && cd ..")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
