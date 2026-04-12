#!/usr/bin/env python3
"""
Phone Assistant Agent - Quick Start Script
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    print("=" * 60)
    print("🤖 PHONE ASSISTANT AGENT 🤖")
    print("Intelligent Call Management with AI")
    print("=" * 60)

def check_python():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_node():
    """Check Node.js version"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  Node.js not found - Frontend will not work")
    return False

def install_backend_deps():
    """Install backend dependencies"""
    print("\n📦 Installing backend dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=False)
        print("✅ Backend dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install backend dependencies")
        return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path('.env')
    if env_file.exists():
        print("✅ .env file exists")
        return True
    
    env_example = Path('.env.example')
    if env_example.exists():
        env_example.copy(env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file with your API keys")
        return True
    else:
        print("❌ .env.example not found")
        return False

def start_backend():
    """Start the backend server"""
    print("\n🚀 Starting backend server...")
    try:
        os.system(f'"{sys.executable}" -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000')
    except KeyboardInterrupt:
        print("\n👋 Backend server stopped")

def start_frontend():
    """Start the frontend development server"""
    if not Path('frontend/package.json').exists():
        print("❌ Frontend package.json not found")
        return False
    
    print("\n🎨 Starting frontend server...")
    try:
        os.chdir('frontend')
        subprocess.run(['npm', 'run', 'dev'], check=False)
    except KeyboardInterrupt:
        print("\n👋 Frontend server stopped")
    finally:
        os.chdir('..')
    return True

def check_api_health():
    """Check if API is accessible"""
    import requests
    try:
        response = requests.get('http://localhost:8000/api/v1/health', timeout=5)
        if response.status_code == 200:
            print("✅ API is running and healthy")
            return True
    except requests.RequestException:
        pass
    
    print("⚠️  API not accessible - make sure backend is running")
    return False

def main():
    print_banner()
    
    # Check system requirements
    if not check_python():
        return 1
    
    node_available = check_node()
    
    # Check current directory
    if not Path('requirements.txt').exists():
        print("❌ Please run this script from the phone_assistant_agent directory")
        return 1
    
    # Install dependencies
    if not install_backend_deps():
        return 1
    
    # Create environment file
    if not create_env_file():
        return 1
    
    # Check if .env has required keys
    env_file = Path('.env')
    if env_file.exists():
        env_content = env_file.read_text()
        if 'OPENAI_API_KEY=' not in env_content or 'your-openai-api-key' in env_content:
            print("\n⚠️  IMPORTANT: Please edit .env file and add your API keys")
            print("   - OpenAI API Key (required for basic functionality)")
            print("   - Twilio credentials (for phone calls)")
            print("   - Other API keys as needed")
    
    print("\n" + "=" * 60)
    print("🎯 SETUP COMPLETE!")
    print("=" * 60)
    
    while True:
        print("\nChoose an option:")
        print("1. Start Backend Server (API)")
        print("2. Start Frontend Server (Web UI)")
        print("3. Start Both Servers")
        print("4. Check API Health")
        print("5. Open Documentation")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            start_backend()
        elif choice == '2':
            if node_available:
                start_frontend()
            else:
                print("❌ Node.js required for frontend")
        elif choice == '3':
            print("🚀 Starting both servers...")
            print("Backend: http://localhost:8000")
            print("Frontend: http://localhost:3000")
            print("Press Ctrl+C to stop all servers")
            try:
                subprocess.Popen([sys.executable, '-m', 'uvicorn', 'backend.main:app', '--reload', '--host', '0.0.0.0', '--port', '8000'])
                if node_available:
                    os.chdir('frontend')
                    subprocess.run(['npm', 'run', 'dev'])
                else:
                    print("⚠️  Node.js not available - backend only")
                    try:
                        while True:
                            input("Press Ctrl+C to stop backend...")
                    except KeyboardInterrupt:
                        pass
            except KeyboardInterrupt:
                print("\n👋 Shutting down servers...")
        elif choice == '4':
            check_api_health()
        elif choice == '5':
            print("\n📚 Documentation:")
            print("   - Local API docs: http://localhost:8000/docs")
            print("   - Deployment guide: DEPLOYMENT.md")
            print("   - README: README.md")
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice")
    
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)