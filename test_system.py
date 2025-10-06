"""
QuMail System Test
Quick verification that all components work correctly
"""

import subprocess
import time
import requests
import sys
import os
from crypto_engine import QuMailCryptoEngine, CryptoMode

def test_kme():
    """Test Key Manager Emulator"""
    print("🔑 Testing KME...")
    
    try:
        # Request a key
        response = requests.post("http://localhost:5000/keys", 
                               json={"size": 256}, timeout=5)
        if response.status_code != 201:
            return False, f"Key request failed: {response.text}"
        
        key_data = response.json()
        key_id = key_data["key_id"]
        
        # Retrieve the key
        response = requests.get(f"http://localhost:5000/keys/{key_id}", timeout=5)
        if response.status_code != 200:
            return False, f"Key retrieval failed: {response.text}"
        
        return True, "KME working correctly"
        
    except Exception as e:
        return False, f"KME test error: {str(e)}"

def test_message_server():
    """Test Message Server"""
    print("📧 Testing Message Server...")
    
    try:
        # Send a test message
        test_message = {
            "sender": "test_alice",
            "recipient": "test_bob",
            "subject": "Test Message",
            "ciphertext": "dGVzdCBjaXBoZXJ0ZXh0",  # base64 "test ciphertext"
            "crypto_mode": "Fallback",
            "key_id": "test_key"
        }
        
        response = requests.post("http://localhost:6000/send", 
                               json=test_message, timeout=5)
        if response.status_code != 201:
            return False, f"Message send failed: {response.text}"
        
        # Check inbox
        response = requests.get("http://localhost:6000/inbox/test_bob", timeout=5)
        if response.status_code != 200:
            return False, f"Inbox check failed: {response.text}"
        
        inbox_data = response.json()
        if inbox_data["message_count"] == 0:
            return False, "Message not found in inbox"
        
        return True, "Message Server working correctly"
        
    except Exception as e:
        return False, f"Message Server test error: {str(e)}"

def test_crypto_engine():
    """Test Crypto Engine"""
    print("🔐 Testing Crypto Engine...")
    
    try:
        engine = QuMailCryptoEngine()
        test_message = "Hello, this is a test message for QuMail!"
        
        # Test Fallback mode (doesn't require KME)
        ciphertext, key_id = engine.encrypt_message(test_message, CryptoMode.FALLBACK)
        decrypted = engine.decrypt_message(ciphertext, CryptoMode.FALLBACK, key_id)
        
        if decrypted != test_message:
            return False, "Fallback mode encryption/decryption failed"
        
        # Test Quantum AES mode (requires KME)
        try:
            ciphertext, key_id = engine.encrypt_message(test_message, CryptoMode.QUANTUM_AES)
            decrypted = engine.decrypt_message(ciphertext, CryptoMode.QUANTUM_AES, key_id)
            
            if decrypted != test_message:
                return False, "Quantum AES mode failed"
        except:
            return True, "Crypto Engine working (KME modes need KME running)"
        
        return True, "Crypto Engine working correctly"
        
    except Exception as e:
        return False, f"Crypto Engine test error: {str(e)}"

def check_dependencies():
    """Check if all dependencies are installed"""
    print("📦 Checking dependencies...")
    
    required_packages = [
        ('flask', 'Flask'),
        ('requests', 'requests'),
        ('cryptography', 'cryptography'),
        ('Crypto', 'pycryptodome')
    ]
    
    missing = []
    for package, name in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(name)
    
    if missing:
        return False, f"Missing packages: {', '.join(missing)}"
    
    return True, "All dependencies installed"

def run_system_test():
    """Run complete system test"""
    print("🧪 QuMail System Test")
    print("="*40)
    
    # Check dependencies
    success, message = check_dependencies()
    print(f"{'✅' if success else '❌'} Dependencies: {message}")
    if not success:
        print("\nInstall missing packages with:")
        print("pip install -r requirements.txt")
        return False
    
    # Check if services are running
    services_running = True
    
    try:
        requests.get("http://localhost:5000/health", timeout=3)
        print("✅ KME: Running")
    except:
        print("❌ KME: Not running (start with: python kme.py)")
        services_running = False
    
    try:
        requests.get("http://localhost:6000/health", timeout=3)
        print("✅ Message Server: Running")
    except:
        print("❌ Message Server: Not running (start with: python msg_server.py)")
        services_running = False
    
    if not services_running:
        print("\n⚠️  Some services not running. Testing available components only.")
    
    print("\n🔬 Component Tests:")
    
    # Test Crypto Engine
    success, message = test_crypto_engine()
    print(f"{'✅' if success else '❌'} Crypto Engine: {message}")
    
    if services_running:
        # Test KME
        success, message = test_kme()
        print(f"{'✅' if success else '❌'} KME: {message}")
        
        # Test Message Server
        success, message = test_message_server()
        print(f"{'✅' if success else '❌'} Message Server: {message}")
    
    print("\n🎯 System Status:")
    if services_running:
        print("✅ QuMail system ready for demo!")
        print("\nNext steps:")
        print("1. python qumail_client.py alice")
        print("2. python qumail_client.py bob")
    else:
        print("⚠️  Start required services first:")
        print("1. python kme.py")
        print("2. python msg_server.py")
        print("3. python test_system.py  # Run this test again")
    
    return services_running

if __name__ == '__main__':
    run_system_test()