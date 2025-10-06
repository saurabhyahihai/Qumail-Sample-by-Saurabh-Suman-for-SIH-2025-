"""
Key Manager Emulator (KME)
Implements ETSI GS QKD 014 REST API standard for quantum key distribution simulation
"""

from flask import Flask, request, jsonify
import secrets
import uuid
import base64
from datetime import datetime, timedelta
import threading
import time

app = Flask(__name__)

# In-memory storage for keys
key_storage = {}
key_metadata = {}

class QKDKey:
    def __init__(self, key_data, length, created_at):
        self.key_data = key_data
        self.length = length
        self.created_at = created_at
        self.accessed = False
        self.access_count = 0

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "QKD Key Manager Emulator",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/keys', methods=['POST'])
def request_key():
    """
    Request a new quantum key
    ETSI GS QKD 014 compliant endpoint
    """
    try:
        data = request.get_json()
        
        # Default parameters
        key_length = data.get('size', 256)  # Default 256 bits (32 bytes)
        key_length_bytes = key_length // 8
        
        # Validate key length
        if key_length < 8 or key_length > 8192:  # Reasonable limits
            return jsonify({
                "error": "Invalid key length",
                "message": "Key length must be between 8 and 8192 bits"
            }), 400
        
        # Generate cryptographically secure random key
        key_data = secrets.token_bytes(key_length_bytes)
        key_id = str(uuid.uuid4())
        
        # Store the key
        qkd_key = QKDKey(
            key_data=key_data,
            length=key_length,
            created_at=datetime.now()
        )
        
        key_storage[key_id] = qkd_key
        
        # Return key metadata (ETSI compliant response)
        response = {
            "key_id": key_id,
            "size": key_length,
            "status": "ready",
            "created_at": qkd_key.created_at.isoformat(),
            "expires_at": (qkd_key.created_at + timedelta(hours=1)).isoformat()
        }
        
        print(f"[KME] Generated key {key_id[:8]}... ({key_length} bits)")
        return jsonify(response), 201
        
    except Exception as e:
        return jsonify({
            "error": "Key generation failed",
            "message": str(e)
        }), 500

@app.route('/keys/<key_id>', methods=['GET'])
def get_key(key_id):
    """
    Retrieve a quantum key by ID
    ETSI GS QKD 014 compliant endpoint
    """
    try:
        if key_id not in key_storage:
            return jsonify({
                "error": "Key not found",
                "message": f"No key with ID {key_id}"
            }), 404
        
        qkd_key = key_storage[key_id]
        
        # Check if key has expired (1 hour TTL for demo)
        if datetime.now() > qkd_key.created_at + timedelta(hours=1):
            del key_storage[key_id]
            return jsonify({
                "error": "Key expired",
                "message": "The requested key has expired"
            }), 410
        
        # Mark as accessed
        qkd_key.accessed = True
        qkd_key.access_count += 1
        
        # Encode key data as base64 for JSON transport
        key_b64 = base64.b64encode(qkd_key.key_data).decode('utf-8')
        
        response = {
            "key_id": key_id,
            "key": key_b64,
            "size": qkd_key.length,
            "created_at": qkd_key.created_at.isoformat(),
            "access_count": qkd_key.access_count
        }
        
        print(f"[KME] Key {key_id[:8]}... accessed (count: {qkd_key.access_count})")
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            "error": "Key retrieval failed",
            "message": str(e)
        }), 500

@app.route('/keys/<key_id>', methods=['DELETE'])
def delete_key(key_id):
    """
    Delete a quantum key (security cleanup)
    """
    try:
        if key_id not in key_storage:
            return jsonify({
                "error": "Key not found",
                "message": f"No key with ID {key_id}"
            }), 404
        
        del key_storage[key_id]
        print(f"[KME] Key {key_id[:8]}... deleted")
        
        return jsonify({
            "message": "Key deleted successfully",
            "key_id": key_id
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Key deletion failed",
            "message": str(e)
        }), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """
    Get KME statistics
    """
    total_keys = len(key_storage)
    accessed_keys = sum(1 for k in key_storage.values() if k.accessed)
    
    return jsonify({
        "total_keys": total_keys,
        "accessed_keys": accessed_keys,
        "unused_keys": total_keys - accessed_keys,
        "timestamp": datetime.now().isoformat()
    })

def cleanup_expired_keys():
    """Background task to clean up expired keys"""
    while True:
        try:
            current_time = datetime.now()
            expired_keys = []
            
            for key_id, qkd_key in key_storage.items():
                if current_time > qkd_key.created_at + timedelta(hours=1):
                    expired_keys.append(key_id)
            
            for key_id in expired_keys:
                del key_storage[key_id]
                print(f"[KME] Cleaned up expired key {key_id[:8]}...")
                
            time.sleep(300)  # Check every 5 minutes
            
        except Exception as e:
            print(f"[KME] Cleanup error: {e}")
            time.sleep(60)

if __name__ == '__main__':
    print("="*50)
    print("  QuMail Key Manager Emulator (KME)")
    print("  ETSI GS QKD 014 Compatible")
    print("="*50)
    print("Endpoints:")
    print("  POST /keys          - Request new quantum key")
    print("  GET  /keys/<id>     - Retrieve quantum key")
    print("  DELETE /keys/<id>   - Delete quantum key")
    print("  GET  /health        - Health check")
    print("  GET  /stats         - KME statistics")
    print("="*50)
    
    # Start background cleanup task
    cleanup_thread = threading.Thread(target=cleanup_expired_keys, daemon=True)
    cleanup_thread.start()
    
    # Start Flask server
    app.run(host='localhost', port=5000, debug=False)