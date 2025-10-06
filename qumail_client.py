"""
QuMail Client
Command-line interface for the secure quantum email system
"""

import os
import sys
import requests
import json
from datetime import datetime
from typing import List, Dict
import time

from crypto_engine import QuMailCryptoEngine, CryptoMode

class QuMailClient:
    def __init__(self, user_id: str, kme_url="http://localhost:5000", 
                 msg_server_url="http://localhost:6000"):
        self.user_id = user_id
        self.kme_url = kme_url
        self.msg_server_url = msg_server_url
        self.crypto_engine = QuMailCryptoEngine(kme_url)
        self.running = True
        
    def display_banner(self):
        """Display QuMail banner"""
        print("="*60)
        print("  ██████╗ ██╗   ██╗███╗   ███╗ █████╗ ██╗██╗     ")
        print(" ██╔═══██╗██║   ██║████╗ ████║██╔══██╗██║██║     ")
        print(" ██║   ██║██║   ██║██╔████╔██║███████║██║██║     ")
        print(" ██║▄▄ ██║██║   ██║██║╚██╔╝██║██╔══██║██║██║     ")
        print(" ╚██████╔╝╚██████╔╝██║ ╚═╝ ██║██║  ██║██║███████╗")
        print("  ╚══▀▀═╝  ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚══════╝")
        print("="*60)
        print(f"  Quantum-Secure Email System")
        print(f"  User: {self.user_id}")
        print(f"  KME: {self.kme_url}")
        print(f"  Message Server: {self.msg_server_url}")
        print("="*60)
    
    def display_menu(self):
        """Display main menu"""
        print("\n📧 QuMail Menu:")
        print("1. 📝 Compose & Send Message")
        print("2. 📥 Check Inbox")
        print("3. 📤 Check Outbox")
        print("4. 🔧 System Status")
        print("5. 📊 Statistics")
        print("6. 🧹 Clear All Messages")
        print("7. ❓ Help")
        print("8. 🚪 Exit")
        print("-" * 40)
    
    def check_system_status(self):
        """Check if KME and Message Server are running"""
        print("\n🔧 System Status Check...")
        
        # Check KME
        try:
            response = requests.get(f"{self.kme_url}/health", timeout=5)
            if response.status_code == 200:
                print("✅ KME (Key Manager): Online")
            else:
                print("❌ KME (Key Manager): Error")
        except:
            print("❌ KME (Key Manager): Offline")
        
        # Check Message Server
        try:
            response = requests.get(f"{self.msg_server_url}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Message Server: Online")
            else:
                print("❌ Message Server: Error")
        except:
            print("❌ Message Server: Offline")
    
    def select_crypto_mode(self) -> CryptoMode:
        """Let user select cryptographic mode"""
        print("\n🔐 Select Security Mode:")
        print("1. 🌌 Quantum OTP (One-Time Pad)")
        print("2. 🔑 Quantum-Aided AES")
        print("3. 🛡️  Hybrid PQC (Post-Quantum + QKD)")
        print("4. 🔒 Fallback (Standard AES-256)")
        
        while True:
            try:
                choice = input("\nEnter choice (1-4): ").strip()
                if choice == "1":
                    return CryptoMode.QUANTUM_OTP
                elif choice == "2":
                    return CryptoMode.QUANTUM_AES
                elif choice == "3":
                    return CryptoMode.HYBRID_PQC
                elif choice == "4":
                    return CryptoMode.FALLBACK
                else:
                    print("❌ Invalid choice. Please enter 1-4.")
            except (ValueError, KeyboardInterrupt):
                print("❌ Invalid input. Please try again.")
    
    def compose_and_send(self):
        """Compose and send a new message"""
        print("\n📝 Compose New Message")
        print("-" * 30)
        
        try:
            # Get recipient
            recipient = input("To: ").strip()
            if not recipient:
                print("❌ Recipient is required.")
                return
            
            # Get subject
            subject = input("Subject: ").strip()
            if not subject:
                subject = "(No Subject)"
            
            # Get message body
            print("Message (press Enter twice to finish):")
            lines = []
            empty_lines = 0
            while empty_lines < 2:
                line = input()
                if line.strip() == "":
                    empty_lines += 1
                else:
                    empty_lines = 0
                lines.append(line)
            
            message_body = "\n".join(lines[:-2])  # Remove the last two empty lines
            
            if not message_body.strip():
                print("❌ Message body is required.")
                return
            
            # Select crypto mode
            crypto_mode = self.select_crypto_mode()
            
            print(f"\n🔐 Encrypting with {crypto_mode.value}...")
            
            # Encrypt the message
            full_message = f"Subject: {subject}\n\n{message_body}"
            ciphertext, key_id = self.crypto_engine.encrypt_message(full_message, crypto_mode)
            
            # Send the message
            print("📤 Sending message...")
            response = requests.post(f"{self.msg_server_url}/send", json={
                "sender": self.user_id,
                "recipient": recipient,
                "subject": subject,
                "ciphertext": ciphertext,
                "crypto_mode": crypto_mode.value,
                "key_id": key_id
            }, timeout=10)
            
            if response.status_code == 201:
                result = response.json()
                print(f"✅ Message sent successfully!")
                print(f"   Message ID: {result['message_id']}")
                print(f"   Timestamp: {result['timestamp']}")
            else:
                print(f"❌ Failed to send message: {response.text}")
                
        except KeyboardInterrupt:
            print("\n❌ Message composition cancelled.")
        except Exception as e:
            print(f"❌ Error sending message: {str(e)}")
    
    def check_inbox(self):
        """Check and display inbox messages"""
        print(f"\n📥 Inbox for {self.user_id}")
        print("-" * 40)
        
        try:
            response = requests.get(f"{self.msg_server_url}/inbox/{self.user_id}", timeout=10)
            
            if response.status_code != 200:
                print(f"❌ Failed to fetch inbox: {response.text}")
                return
            
            data = response.json()
            messages = data.get("messages", [])
            
            if not messages:
                print("📭 No messages in inbox.")
                return
            
            print(f"📬 {len(messages)} message(s) found:")
            print()
            
            for i, msg in enumerate(messages, 1):
                # Display message header
                read_status = "📖" if msg["read"] else "📩"
                print(f"{read_status} Message {i}:")
                print(f"   From: {msg['sender']}")
                print(f"   Subject: {msg['subject'] or '(No Subject)'}")
                print(f"   Mode: {msg['crypto_mode']}")
                print(f"   Time: {msg['timestamp']}")
                print(f"   ID: {msg['message_id'][:8]}...")
                
                # Ask if user wants to read this message
                read_choice = input(f"   Read this message? (y/n): ").strip().lower()
                
                if read_choice == 'y':
                    self.read_message(msg)
                    
                print()
            
        except Exception as e:
            print(f"❌ Error checking inbox: {str(e)}")
    
    def read_message(self, msg: Dict):
        """Decrypt and display a specific message"""
        try:
            print("\n🔓 Decrypting message...")
            
            # Convert crypto mode string back to enum
            crypto_mode = CryptoMode(msg["crypto_mode"])
            
            # Decrypt the message
            decrypted_content = self.crypto_engine.decrypt_message(
                msg["ciphertext"], 
                crypto_mode, 
                msg["key_id"]
            )
            
            print("="*50)
            print(f"📧 Message from {msg['sender']}")
            print("="*50)
            print(decrypted_content)
            print("="*50)
            
            # Mark as read
            requests.post(f"{self.msg_server_url}/message/{msg['message_id']}/read", timeout=5)
            
        except Exception as e:
            print(f"❌ Error decrypting message: {str(e)}")
    
    def check_outbox(self):
        """Check and display sent messages"""
        print(f"\n📤 Outbox for {self.user_id}")
        print("-" * 40)
        
        try:
            response = requests.get(f"{self.msg_server_url}/outbox/{self.user_id}", timeout=10)
            
            if response.status_code != 200:
                print(f"❌ Failed to fetch outbox: {response.text}")
                return
            
            data = response.json()
            messages = data.get("messages", [])
            
            if not messages:
                print("📭 No sent messages.")
                return
            
            print(f"📬 {len(messages)} sent message(s):")
            print()
            
            for i, msg in enumerate(messages, 1):
                print(f"📤 Message {i}:")
                print(f"   To: {msg['recipient']}")
                print(f"   Subject: {msg['subject'] or '(No Subject)'}")
                print(f"   Mode: {msg['crypto_mode']}")
                print(f"   Time: {msg['timestamp']}")
                print(f"   ID: {msg['message_id'][:8]}...")
                print()
            
        except Exception as e:
            print(f"❌ Error checking outbox: {str(e)}")
    
    def show_statistics(self):
        """Display system statistics"""
        print("\n📊 System Statistics")
        print("-" * 30)
        
        try:
            # KME Stats
            kme_response = requests.get(f"{self.kme_url}/stats", timeout=5)
            if kme_response.status_code == 200:
                kme_stats = kme_response.json()
                print("🔑 Key Manager Statistics:")
                print(f"   Total Keys: {kme_stats['total_keys']}")
                print(f"   Used Keys: {kme_stats['accessed_keys']}")
                print(f"   Unused Keys: {kme_stats['unused_keys']}")
            
            # Message Server Stats
            msg_response = requests.get(f"{self.msg_server_url}/stats", timeout=5)
            if msg_response.status_code == 200:
                msg_stats = msg_response.json()
                print("\n📧 Message Server Statistics:")
                print(f"   Total Users: {msg_stats['total_users']}")
                print(f"   Total Messages: {msg_stats['total_messages']}")
                print("   Crypto Mode Distribution:")
                for mode, count in msg_stats.get('crypto_mode_distribution', {}).items():
                    print(f"     {mode}: {count}")
            
        except Exception as e:
            print(f"❌ Error fetching statistics: {str(e)}")
    
    def clear_all_messages(self):
        """Clear all messages from the system"""
        print("\n🧹 Clear All Messages")
        print("⚠️  This will delete ALL messages in the system!")
        
        confirm = input("Are you sure? Type 'DELETE' to confirm: ").strip()
        
        if confirm == "DELETE":
            try:
                response = requests.post(f"{self.msg_server_url}/clear", timeout=10)
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ Cleared {result['messages_deleted']} messages.")
                else:
                    print(f"❌ Failed to clear messages: {response.text}")
            except Exception as e:
                print(f"❌ Error clearing messages: {str(e)}")
        else:
            print("❌ Operation cancelled.")
    
    def show_help(self):
        """Display help information"""
        print("\n❓ QuMail Help")
        print("="*50)
        print("🌌 Quantum OTP: Perfect security using quantum keys")
        print("   - Uses QKD key same length as message")
        print("   - Theoretically unbreakable")
        print("   - Best for short, critical messages")
        print()
        print("🔑 Quantum-Aided AES: AES with quantum key seeding")
        print("   - Uses 256-bit QKD key for AES encryption")
        print("   - Fast and efficient")
        print("   - Good for most messages")
        print()
        print("🛡️  Hybrid PQC: Post-Quantum + QKD combination")
        print("   - Combines quantum and post-quantum security")
        print("   - Future-proof against quantum computers")
        print("   - Highest security level")
        print()
        print("🔒 Fallback: Standard AES-256 encryption")
        print("   - Uses when quantum keys unavailable")
        print("   - Standard industry encryption")
        print("   - Works without KME connection")
        print("="*50)
    
    def run(self):
        """Main application loop"""
        self.display_banner()
        self.check_system_status()
        
        while self.running:
            try:
                self.display_menu()
                choice = input("Enter your choice (1-8): ").strip()
                
                if choice == "1":
                    self.compose_and_send()
                elif choice == "2":
                    self.check_inbox()
                elif choice == "3":
                    self.check_outbox()
                elif choice == "4":
                    self.check_system_status()
                elif choice == "5":
                    self.show_statistics()
                elif choice == "6":
                    self.clear_all_messages()
                elif choice == "7":
                    self.show_help()
                elif choice == "8":
                    print("\n👋 Goodbye from QuMail!")
                    self.running = False
                else:
                    print("❌ Invalid choice. Please enter 1-8.")
                
                if self.running:
                    input("\nPress Enter to continue...")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye from QuMail!")
                self.running = False
            except Exception as e:
                print(f"❌ Unexpected error: {str(e)}")

def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python qumail_client.py <user_id>")
        print("Example: python qumail_client.py alice")
        sys.exit(1)
    
    user_id = sys.argv[1]
    
    # Check if servers are accessible
    try:
        requests.get("http://localhost:5000/health", timeout=3)
        requests.get("http://localhost:6000/health", timeout=3)
    except:
        print("❌ Cannot connect to QuMail servers.")
        print("Please ensure KME and Message Server are running:")
        print("   python kme.py")
        print("   python msg_server.py")
        sys.exit(1)
    
    client = QuMailClient(user_id)
    client.run()

if __name__ == '__main__':
    main()