# QuMail Demo System

A quantum-secure email demonstration system implementing ETSI GS QKD 014 standards. A video demonstration of the project can be found [here](https://youtu.be/yMoe6vIEadM).

## 🌟 Features

- **Quantum One-Time Pad (OTP)**: Perfect security using quantum key distribution
- **Quantum-Aided AES**: AES encryption with quantum-derived keys  
- **Hybrid Post-Quantum Cryptography**: Combined QKD + PQC security
- **Fallback Mode**: Standard AES-256 when quantum keys unavailable
- **ETSI GS QKD 014 Compliant**: Standard quantum key management interface
- **Real Network Transport**: Encrypted messages over HTTP

## 🏗️ Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Alice    │    │     KME     │    │     Bob     │
│  (Client)   │◄──►│(Key Manager)│◄──►│  (Client)   │
└─────────────┘    └─────────────┘    └─────────────┘
       │                                      │
       └──────────► Message Server ◄─────────┘
                   (HTTP Transport)
```

## 📋 Components

1. **Key Manager Emulator (KME)** - `kme.py`
   - ETSI GS QKD 014 compliant REST API
   - Quantum key generation and distribution
   - Port: 5000

2. **Message Server** - `msg_server.py`
   - Encrypted message transport layer
   - Inbox/outbox management
   - Port: 6000

3. **Crypto Engine** - `crypto_engine.py`
   - Four cryptographic modes
   - Quantum key integration
   - Real encryption/decryption

4. **QuMail Client** - `qumail_client.py`
   - Command-line email interface
   - Multi-mode encryption selection
   - Message composition and reading

## 🚀 Quick Start

### Prerequisites

```bash
pip install -r requirements.txt
```

### Option 1: Automatic Demo Launch
```bash
python demo_launcher.py
```

### Option 2: Manual Launch

**Terminal 1 - Start Services:**
```bash
# Start Key Manager
python kme.py

# In another terminal, start Message Server
python msg_server.py
```

**Terminal 2 - Alice's Client:**
```bash
python qumail_client.py alice
```

**Terminal 3 - Bob's Client:**
```bash
python qumail_client.py bob
```

## 🎯 Demo Workflow

1. **Alice composes a message**
   - Select recipient: `bob`
   - Choose security mode: `Quantum OTP`
   - Write message content

2. **System encrypts message**
   - Requests quantum key from KME
   - Encrypts using selected mode
   - Sends ciphertext to message server

3. **Bob receives message**
   - Fetches encrypted message
   - Retrieves quantum key from KME
   - Decrypts and displays plaintext

4. **Network traffic shows only encrypted data**

## 🔐 Security Modes

### 1. Quantum OTP
- **Perfect Security**: Information-theoretically secure
- **Key Usage**: One-time quantum key same length as message
- **Best For**: Short, critical messages
- **Quantum Advantage**: Unbreakable even with infinite computing power

### 2. Quantum-Aided AES
- **Practical Security**: AES-256 with quantum key seeding
- **Key Usage**: 256-bit quantum key as AES symmetric key
- **Best For**: Most general messages
- **Quantum Advantage**: Key distribution security

### 3. Hybrid PQC
- **Future-Proof**: Combines quantum + post-quantum cryptography
- **Key Usage**: QKD key + PQC key exchange → hybrid key
- **Best For**: Maximum security requirements
- **Quantum Advantage**: Protection against classical AND quantum attacks

### 4. Fallback Mode
- **Compatibility**: Standard AES-256 encryption
- **Key Usage**: Static key (no quantum requirement)
- **Best For**: When KME unavailable
- **Quantum Advantage**: None (classical security)

## 🔍 Monitoring

### Key Manager Statistics
```bash
curl http://localhost:5000/stats
```

### Message Server Statistics  
```bash
curl http://localhost:6000/stats
```

### Health Checks
```bash
curl http://localhost:5000/health
curl http://localhost:6000/health
```

## 🛠️ API Reference

### KME Endpoints (ETSI GS QKD 014)

**Request Quantum Key:**
```http
POST /keys
Content-Type: application/json

{
  "size": 256
}
```

**Retrieve Quantum Key:**
```http
GET /keys/{key_id}
```

### Message Server Endpoints

**Send Message:**
```http
POST /send
Content-Type: application/json

{
  "sender": "alice",
  "recipient": "bob", 
  "subject": "Test Message",
  "ciphertext": "base64_encrypted_content",
  "crypto_mode": "QuantumOTP",
  "key_id": "uuid_from_kme"
}
```

**Get Inbox:**
```http
GET /inbox/{user_id}
```

## 🧪 Testing

Run crypto engine tests:
```bash
python crypto_engine.py
```

## 📁 Project Structure

```
qumail-demo/
├── requirements.txt      # Python dependencies
├── demo_launcher.py     # Automatic demo launcher
├── kme.py              # Key Manager Emulator
├── msg_server.py       # Message transport server
├── crypto_engine.py    # Cryptographic engine
├── qumail_client.py    # Email client interface
└── README.md           # This file
```

## 🔬 Technical Details

### Quantum OTP Implementation
- Uses `secrets.token_bytes()` for cryptographically secure random keys
- XOR operation: `ciphertext = message ⊕ quantum_key`
- Key length exactly matches message length
- One-time use enforced by KME

### Quantum-Aided AES Implementation
- AES-256 in CBC mode
- 256-bit quantum key used directly as AES key
- Random IV for each encryption
- PKCS7 padding for block alignment

### Hybrid PQC Implementation
- RSA-2048 simulates post-quantum key exchange (Kyber in production)
- PBKDF2 combines QKD + PQC shared secrets
- AES-GCM for authenticated encryption
- Forward secrecy through ephemeral keys

### Security Considerations
- Keys expire after 1 hour (configurable)
- Automatic key cleanup in KME
- No key reuse in Quantum OTP mode
- Secure random number generation throughout

## 📊 Demo Metrics

The system tracks:
- Total quantum keys generated
- Key usage statistics
- Message count by crypto mode
- User activity patterns
- System performance metrics

## 🎓 Educational Value

This demo illustrates:
1. **Quantum Key Distribution**: How QKD provides unconditional security
2. **Post-Quantum Cryptography**: Preparing for quantum computer threats
3. **Hybrid Security Models**: Combining multiple cryptographic approaches
4. **Standards Compliance**: Real-world QKD API implementation
5. **Network Security**: End-to-end encryption over insecure channels

## ⚡ Performance Notes

- Quantum OTP: Linear with message size
- Quantum AES: Constant time (fast)
- Hybrid PQC: Higher overhead but most secure
- Fallback: Fastest (no KME communication)

## 🔧 Troubleshooting

**"Cannot connect to KME":**
- Ensure `python kme.py` is running
- Check port 5000 availability

**"Cannot connect to Message Server":**
- Ensure `python msg_server.py` is running  
- Check port 6000 availability

**"Key not found":**
- Keys expire after 1 hour
- Try sending a new message

**"Import errors":**
- Run `pip install -r requirements.txt`
- Ensure Python 3.11+ is used

## 🏆 Demo Objectives Achieved

✅ **Realistic Quantum Email Simulation**
✅ **ETSI Standard Compliance**
✅ **Multiple Cryptographic Modes**
✅ **Network-based Message Transport**
✅ **Real Encryption/Decryption**
✅ **User-friendly Interface**
✅ **Comprehensive Monitoring**
✅ **Educational Documentation**

---

*Prepared by Saurabh Suman*
