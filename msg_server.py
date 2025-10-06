"""
QuMail Message Server
Handles encrypted message storage and retrieval (simulates email transport)
"""

from flask import Flask, request, jsonify
from datetime import datetime
import uuid
import json

app = Flask(__name__)

# In-memory message storage
# Structure: {recipient_id: [messages]}
message_inbox = {}
message_outbox = {}

class QuMailMessage:
    def __init__(self, sender, recipient, ciphertext, crypto_mode, key_id, 
                 subject="", timestamp=None, message_id=None):
        self.message_id = message_id or str(uuid.uuid4())
        self.sender = sender
        self.recipient = recipient
        self.subject = subject
        self.ciphertext = ciphertext
        self.crypto_mode = crypto_mode
        self.key_id = key_id
        self.timestamp = timestamp or datetime.now()
        self.read = False

    def to_dict(self):
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "subject": self.subject,
            "ciphertext": self.ciphertext,
            "crypto_mode": self.crypto_mode,
            "key_id": self.key_id,
            "timestamp": self.timestamp.isoformat(),
            "read": self.read
        }

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "QuMail Message Server",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/send', methods=['POST'])
def send_message():
    """
    Send an encrypted message
    Expected payload:
    {
        "sender": "user_id",
        "recipient": "user_id", 
        "subject": "message subject",
        "ciphertext": "base64_encrypted_content",
        "crypto_mode": "QuantumOTP|QuantumAES|HybridPQC|Fallback",
        "key_id": "uuid_from_kme"
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['sender', 'recipient', 'ciphertext', 'crypto_mode']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "error": "Missing required field",
                    "field": field
                }), 400
        
        # Create message object
        message = QuMailMessage(
            sender=data['sender'],
            recipient=data['recipient'],
            subject=data.get('subject', ''),
            ciphertext=data['ciphertext'],
            crypto_mode=data['crypto_mode'],
            key_id=data.get('key_id', '')
        )
        
        # Store in recipient's inbox
        recipient = data['recipient']
        if recipient not in message_inbox:
            message_inbox[recipient] = []
        
        message_inbox[recipient].append(message)
        
        # Store in sender's outbox
        sender = data['sender']
        if sender not in message_outbox:
            message_outbox[sender] = []
        
        message_outbox[sender].append(message)
        
        print(f"[MSG] Message sent: {sender} -> {recipient} " +
              f"(Mode: {data['crypto_mode']}, ID: {message.message_id[:8]}...)")
        
        return jsonify({
            "status": "sent",
            "message_id": message.message_id,
            "timestamp": message.timestamp.isoformat()
        }), 201
        
    except Exception as e:
        return jsonify({
            "error": "Failed to send message",
            "message": str(e)
        }), 500

@app.route('/inbox/<recipient>', methods=['GET'])
def get_inbox(recipient):
    """
    Retrieve all messages for a recipient
    """
    try:
        messages = message_inbox.get(recipient, [])
        
        # Convert to dictionaries for JSON response
        message_list = [msg.to_dict() for msg in messages]
        
        # Sort by timestamp (newest first)
        message_list.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify({
            "recipient": recipient,
            "message_count": len(message_list),
            "messages": message_list
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Failed to retrieve inbox",
            "message": str(e)
        }), 500

@app.route('/outbox/<sender>', methods=['GET'])
def get_outbox(sender):
    """
    Retrieve all sent messages for a sender
    """
    try:
        messages = message_outbox.get(sender, [])
        
        # Convert to dictionaries for JSON response
        message_list = [msg.to_dict() for msg in messages]
        
        # Sort by timestamp (newest first)
        message_list.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify({
            "sender": sender,
            "message_count": len(message_list),
            "messages": message_list
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Failed to retrieve outbox",
            "message": str(e)
        }), 500

@app.route('/message/<message_id>/read', methods=['POST'])
def mark_as_read(message_id):
    """
    Mark a message as read
    """
    try:
        # Find message in all inboxes
        for recipient, messages in message_inbox.items():
            for message in messages:
                if message.message_id == message_id:
                    message.read = True
                    print(f"[MSG] Message {message_id[:8]}... marked as read")
                    return jsonify({
                        "status": "marked_as_read",
                        "message_id": message_id
                    }), 200
        
        return jsonify({
            "error": "Message not found",
            "message_id": message_id
        }), 404
        
    except Exception as e:
        return jsonify({
            "error": "Failed to mark message as read",
            "message": str(e)
        }), 500

@app.route('/message/<message_id>', methods=['DELETE'])
def delete_message(message_id):
    """
    Delete a message from both inbox and outbox
    """
    try:
        deleted = False
        
        # Remove from all inboxes
        for recipient, messages in message_inbox.items():
            message_inbox[recipient] = [msg for msg in messages if msg.message_id != message_id]
            if len(messages) != len(message_inbox[recipient]):
                deleted = True
        
        # Remove from all outboxes
        for sender, messages in message_outbox.items():
            message_outbox[sender] = [msg for msg in messages if msg.message_id != message_id]
            if len(messages) != len(message_outbox[sender]):
                deleted = True
        
        if deleted:
            print(f"[MSG] Message {message_id[:8]}... deleted")
            return jsonify({
                "status": "deleted",
                "message_id": message_id
            }), 200
        else:
            return jsonify({
                "error": "Message not found",
                "message_id": message_id
            }), 404
            
    except Exception as e:
        return jsonify({
            "error": "Failed to delete message",
            "message": str(e)
        }), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """
    Get message server statistics
    """
    try:
        total_users = len(set(list(message_inbox.keys()) + list(message_outbox.keys())))
        total_messages = sum(len(messages) for messages in message_inbox.values())
        
        # Count by crypto mode
        crypto_mode_stats = {}
        for messages in message_inbox.values():
            for message in messages:
                mode = message.crypto_mode
                crypto_mode_stats[mode] = crypto_mode_stats.get(mode, 0) + 1
        
        return jsonify({
            "total_users": total_users,
            "total_messages": total_messages,
            "crypto_mode_distribution": crypto_mode_stats,
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Failed to get statistics",
            "message": str(e)
        }), 500

@app.route('/clear', methods=['POST'])
def clear_all_messages():
    """
    Clear all messages (for demo reset)
    """
    global message_inbox, message_outbox
    
    message_count = sum(len(messages) for messages in message_inbox.values())
    message_inbox.clear()
    message_outbox.clear()
    
    print(f"[MSG] Cleared {message_count} messages")
    
    return jsonify({
        "status": "cleared",
        "messages_deleted": message_count,
        "timestamp": datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    print("="*50)
    print("  QuMail Message Server")
    print("  Secure Message Transport Layer")
    print("="*50)
    print("Endpoints:")
    print("  POST /send                    - Send encrypted message")
    print("  GET  /inbox/<recipient>       - Get inbox messages")
    print("  GET  /outbox/<sender>         - Get sent messages")
    print("  POST /message/<id>/read       - Mark message as read")
    print("  DELETE /message/<id>          - Delete message")
    print("  GET  /health                  - Health check")
    print("  GET  /stats                   - Server statistics")
    print("  POST /clear                   - Clear all messages")
    print("="*50)
    
    # Start Flask server
    app.run(host='localhost', port=6000, debug=False)