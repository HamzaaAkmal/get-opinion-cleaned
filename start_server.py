#!/usr/bin/env python3
"""
Robust server launcher with Windows socket error handling
This script provides automatic port detection and recovery mechanisms
"""
import os
import sys
import time
import socket
import subprocess
from pathlib import Path

def is_port_available(host, port):
    """Check if a port is available"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex((host, port))
            return result != 0
    except Exception:
        return False

def find_available_port(host, start_port, max_attempts=10):
    """Find an available port starting from start_port"""
    for i in range(max_attempts):
        port = start_port + i
        if is_port_available(host, port):
            return port
    return None

def kill_process_on_port(port):
    """Kill any process using the specified port"""
    try:
        # Windows command to find and kill process on port
        result = subprocess.run(
            ['netstat', '-ano'], 
            capture_output=True, 
            text=True,
            check=False
        )
        
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) > 4:
                        pid = parts[-1]
                        try:
                            subprocess.run(['taskkill', '/PID', pid, '/F'], 
                                         check=False, capture_output=True)
                            print(f"✅ Killed process {pid} using port {port}")
                            time.sleep(1)  # Give it time to clean up
                            return True
                        except Exception:
                            pass
    except Exception as e:
        print(f"⚠️  Could not kill process on port {port}: {e}")
    
    return False

def launch_server():
    """Launch the server with robust error handling"""
    
    # Change to project directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Default configuration
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    preferred_port = int(os.getenv('FLASK_PORT', '5000'))
    
    print("🚀 YouTube Scraper - Robust Server Launcher")
    print("=" * 50)
    
    # First, try to free up the preferred port
    if not is_port_available(host, preferred_port):
        print(f"⚠️  Port {preferred_port} is in use. Attempting to free it...")
        if kill_process_on_port(preferred_port):
            time.sleep(2)  # Wait for cleanup
    
    # Find an available port
    available_port = find_available_port(host, preferred_port)
    
    if not available_port:
        print("❌ Could not find an available port!")
        print("💡 Try manually closing applications and running again.")
        return False
    
    if available_port != preferred_port:
        print(f"🔄 Using port {available_port} instead of {preferred_port}")
        os.environ['FLASK_PORT'] = str(available_port)
    
    print(f"🌍 Starting server on http://{host}:{available_port}")
    print("=" * 50)
    
    try:
        # Import and run the main application
        from main import main
        main()
        return True
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
        return True
        
    except OSError as e:
        if "10038" in str(e):
            print(f"\n❌ Socket error: {e}")
            print("🔧 This is a Windows-specific socket error.")
            print("\n💡 Solutions to try:")
            print("   1. Restart your terminal as administrator")
            print("   2. Disable antivirus temporarily")
            print("   3. Run: netsh winsock reset (requires admin)")
            print("   4. Restart your computer")
            return False
        else:
            print(f"\n❌ Network error: {e}")
            return False
            
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = launch_server()
    sys.exit(0 if success else 1)