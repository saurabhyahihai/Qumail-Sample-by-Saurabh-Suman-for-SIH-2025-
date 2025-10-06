#!/usr/bin/env python3
"""
QuMail Demo Launcher
Automatically starts all required services for the QuMail demonstration
"""

import subprocess
import time
import sys
import os
import signal
import requests
from threading import Thread

class QuMailDemo:
    def __init__(self):
        self.processes = []
        self.running = True
    
    def start_service(self, script_name, service_name, port):
        """Start a service and return the process"""
        print(f"🚀 Starting {service_name}...")
        try:
            if os.name == 'nt':  # Windows
                process = subprocess.Popen([sys.executable, script_name], 
                                         creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:  # Unix/Linux/Mac
                process = subprocess.Popen([sys.executable, script_name])
            
            self.processes.append((process, service_name))
            
            # Wait for service to start
            for i in range(30):  # Wait up to 30 seconds
                try:
                    response = requests.get(f"http://localhost:{port}/health", timeout=1)
                    if response.status_code == 200:
                        print(f"✅ {service_name} started successfully on port {port}")
                        return process
                except:
                    time.sleep(1)
            
            print(f"❌ {service_name} failed to start within 30 seconds")
            return process
            
        except Exception as e:
            print(f"❌ Failed to start {service_name}: {e}")
            return None
    
    def check_dependencies(self):
        """Check if all required Python packages are installed"""
        required_packages = [
            'flask', 'requests', 'cryptography', 'pycryptodome'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                if package == 'pycryptodome':
                    try:
                        __import__('Crypto')
                    except ImportError:
                        missing_packages.append(package)
                else:
                    missing_packages.append(package)
        
        if missing_packages:
            print("❌ Missing required packages:")
            for package in missing_packages:
                print(f"   - {package}")
            print("\nInstall them with:")
            print(f"   pip install {' '.join(missing_packages)}")
            return False
        
        return True
    
    def display_demo_info(self):
        """Display demo instructions"""
        print("="*60)
        print("  QuMail Demo System - Ready!")
        print("="*60)
        print("🎯 Demo Instructions:")
        print()
        print("1. Open TWO separate terminal windows")
        print()
        print("2. In Terminal 1 (Alice):")
        print("   python qumail_client.py alice")
        print()
        print("3. In Terminal 2 (Bob):")
        print("   python qumail_client.py bob")
        print()
        print("4. Send messages between Alice and Bob:")
        print("   - Try different security modes")
        print("   - Watch encryption/decryption in action")
        print("   - Check network traffic (encrypted!)")
        print()
        print("🔧 System Components:")
        print("   ✅ KME (Key Manager): http://localhost:5000")
        print("   ✅ Message Server: http://localhost:6000")
        print()
        print("📊 Monitor endpoints:")
        print("   - KME Stats: http://localhost:5000/stats")
        print("   - Message Stats: http://localhost:6000/stats")
        print()
        print("❌ To stop demo: Press Ctrl+C")
        print("="*60)
    
    def cleanup(self):
        """Clean up all processes"""
        print("\n🧹 Shutting down QuMail Demo...")
        for process, name in self.processes:
            try:
                print(f"   Stopping {name}...")
                process.terminate()
                process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass
        print("✅ Demo shutdown complete")
    
    def run(self):
        """Run the complete demo"""
        print("🌌 QuMail Quantum-Secure Email Demo")
        print("="*40)
        
        # Check dependencies
        if not self.check_dependencies():
            sys.exit(1)
        
        try:
            # Start KME
            kme_process = self.start_service("kme.py", "Key Manager Emulator", 5000)
            if not kme_process:
                sys.exit(1)
            
            time.sleep(2)
            
            # Start Message Server
            msg_process = self.start_service("msg_server.py", "Message Server", 6000)
            if not msg_process:
                sys.exit(1)
            
            time.sleep(2)
            
            # Display demo instructions
            self.display_demo_info()
            
            # Keep running until interrupted
            try:
                while self.running:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
                
        except Exception as e:
            print(f"❌ Demo error: {e}")
        finally:
            self.cleanup()

if __name__ == '__main__':
    demo = QuMailDemo()
    demo.run()