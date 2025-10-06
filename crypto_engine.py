"""
QuMail Crypto Engine
Implements four cryptographic modes:
1. Quantum OTP - Direct XOR with QKD key
2. Quantum-Aided AES - AES with QKD-derived key
3. Hybrid PQC - Combined QKD + Post-Quantum Cryptography
4. Fallback Mode - Standard AES-256
"""

import os
import base64
import hashlib
import secrets
from enum import Enum
from typing import Tuple, Optional
from datetime import datetime

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization

class CryptoMode(Enum):
    QUANTUM_OTP = "QuantumOTP"
    QUANTUM_AES = "QuantumAES"
    HYBRID_PQC = "HybridPQC"
    FALLBACK = "Fallback"

class QuMailCryptoEngine:
    def __init__(self, kme_url="http://localhost:5000"):
        self.kme_url = kme_url
        # Exactly 32 bytes for AES-256
        self.fallback_key = b"QuMail_Demo_Fallback_AES256_Key!"  # 32 bytes exactly
        
    def _request_qkd_key(self, size_bits: int) -> Tuple[str, bytes]:
        """
        Request a quantum key from the KME
        Returns: (key_id, key_bytes)
        """
        import requests
        
        try:
            # Request key from KME
            response = requests.post(f"{self.kme_url}/keys", 
                                   json={"size": size_bits},
                                   timeout=10)
            
            if response.status_code != 201:
                raise Exception(f"KME key request failed: {response.text}")
            
            key_metadata = response.json()
            key_id = key_metadata["key_id"]
            
            # Retrieve the actual key
            key_response = requests.get(f"{self.kme_url}/keys/{key_id}", timeout=10)
            
            if key_response.status_code != 200:
                raise Exception(f"KME key retrieval failed: {key_response.text}")
            
            key_data = key_response.json()
            key_bytes = base64.b64decode(key_data["key"])
            
            print(f"[CRYPTO] QKD key obtained: {key_id[:8]}... ({size_bits} bits)")
            return key_id, key_bytes
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"KME communication error: {str(e)}")
        except Exception as e:
            raise Exception(f"QKD key request failed: {str(e)}")
    
    def _retrieve_qkd_key(self, key_id: str) -> bytes:
        """
        Retrieve an existing quantum key from the KME
        """
        import requests
        
        try:
            response = requests.get(f"{self.kme_url}/keys/{key_id}", timeout=10)
            
            if response.status_code != 200:
                raise Exception(f"KME key retrieval failed: {response.text}")
            
            key_data = response.json()
            key_bytes = base64.b64decode(key_data["key"])
            
            print(f"[CRYPTO] QKD key retrieved: {key_id[:8]}...")
            return key_bytes
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"KME communication error: {str(e)}")
        except Exception as e:
            raise Exception(f"QKD key retrieval failed: {str(e)}")
    
    def quantum_otp_encrypt(self, plaintext: str) -> Tuple[str, str]:
        """
        Quantum One-Time Pad encryption
        Returns: (ciphertext_b64, key_id)
        """
        try:
            plaintext_bytes = plaintext.encode('utf-8')
            key_size_bits = len(plaintext_bytes) * 8
            
            # Request QKD key of exact message length
            key_id, qkd_key = self._request_qkd_key(key_size_bits)
            
            # XOR plaintext with quantum key
            ciphertext_bytes = bytes(a ^ b for a, b in zip(plaintext_bytes, qkd_key))
            ciphertext_b64 = base64.b64encode(ciphertext_bytes).decode('utf-8')
            
            print(f"[CRYPTO] Quantum OTP encryption completed")
            return ciphertext_b64, key_id
            
        except Exception as e:
            raise Exception(f"Quantum OTP encryption failed: {str(e)}")
    
    def quantum_otp_decrypt(self, ciphertext_b64: str, key_id: str) -> str:
        """
        Quantum One-Time Pad decryption
        """
        try:
            ciphertext_bytes = base64.b64decode(ciphertext_b64)
            
            # Retrieve the same QKD key
            qkd_key = self._retrieve_qkd_key(key_id)
            
            # XOR ciphertext with quantum key
            plaintext_bytes = bytes(a ^ b for a, b in zip(ciphertext_bytes, qkd_key))
            plaintext = plaintext_bytes.decode('utf-8')
            
            print(f"[CRYPTO] Quantum OTP decryption completed")
            return plaintext
            
        except Exception as e:
            raise Exception(f"Quantum OTP decryption failed: {str(e)}")
    
    def quantum_aes_encrypt(self, plaintext: str) -> Tuple[str, str]:
        """
        AES encryption with QKD-derived key
        Returns: (ciphertext_b64, key_id)
        """
        try:
            # Request 256-bit QKD key for AES-256
            key_id, qkd_key = self._request_qkd_key(256)
            
            # Use QKD key directly as AES key (32 bytes)
            aes_key = qkd_key[:32]
            
            # Generate random IV
            iv = get_random_bytes(16)
            
            # Encrypt with AES-CBC
            cipher = AES.new(aes_key, AES.MODE_CBC, iv)
            plaintext_bytes = plaintext.encode('utf-8')
            padded_plaintext = pad(plaintext_bytes, AES.block_size)
            ciphertext = cipher.encrypt(padded_plaintext)
            
            # Combine IV + ciphertext
            combined = iv + ciphertext
            ciphertext_b64 = base64.b64encode(combined).decode('utf-8')
            
            print(f"[CRYPTO] Quantum AES encryption completed")
            return ciphertext_b64, key_id
            
        except Exception as e:
            raise Exception(f"Quantum AES encryption failed: {str(e)}")
    
    def quantum_aes_decrypt(self, ciphertext_b64: str, key_id: str) -> str:
        """
        AES decryption with QKD-derived key
        """
        try:
            combined = base64.b64decode(ciphertext_b64)
            
            # Retrieve the QKD key
            qkd_key = self._retrieve_qkd_key(key_id)
            aes_key = qkd_key[:32]
            
            # Split IV and ciphertext
            iv = combined[:16]
            ciphertext = combined[16:]
            
            # Decrypt with AES-CBC
            cipher = AES.new(aes_key, AES.MODE_CBC, iv)
            padded_plaintext = cipher.decrypt(ciphertext)
            plaintext_bytes = unpad(padded_plaintext, AES.block_size)
            plaintext = plaintext_bytes.decode('utf-8')
            
            print(f"[CRYPTO] Quantum AES decryption completed")
            return plaintext
            
        except Exception as e:
            raise Exception(f"Quantum AES decryption failed: {str(e)}")
    
    def hybrid_pqc_encrypt(self, plaintext: str) -> Tuple[str, str]:
        """
        Hybrid Post-Quantum Cryptography encryption
        Combines QKD key with simulated PQC key exchange
        Returns: (ciphertext_b64, key_id)
        """
        try:
            # Request QKD key
            key_id, qkd_key = self._request_qkd_key(256)
            
            # Simulate PQC key exchange (using RSA for demo)
            # In real implementation, this would be Kyber, NTRU, etc.
            pqc_private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048
            )
            pqc_public_key = pqc_private_key.public_key()
            
            # Generate ephemeral secret
            ephemeral_secret = secrets.token_bytes(32)
            
            # Encrypt ephemeral secret with PQC public key
            encrypted_secret = pqc_public_key.encrypt(
                ephemeral_secret,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            # Derive hybrid key: PBKDF2(QKD_key + PQC_secret)
            combined_secret = qkd_key + ephemeral_secret
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'QuMail_Hybrid_Salt',
                iterations=100000,
            )
            hybrid_key = kdf.derive(combined_secret)
            
            # Encrypt with AES-GCM using hybrid key
            iv = get_random_bytes(16)
            cipher = AES.new(hybrid_key, AES.MODE_GCM, nonce=iv)
            plaintext_bytes = plaintext.encode('utf-8')
            ciphertext, auth_tag = cipher.encrypt_and_digest(plaintext_bytes)
            
            # Serialize PQC private key for demo (in real implementation, 
            # only public key would be shared)
            pqc_private_pem = pqc_private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            
            # Package everything
            package = {
                'iv': base64.b64encode(iv).decode('utf-8'),
                'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
                'auth_tag': base64.b64encode(auth_tag).decode('utf-8'),
                'encrypted_secret': base64.b64encode(encrypted_secret).decode('utf-8'),
                'pqc_private_key': base64.b64encode(pqc_private_pem).decode('utf-8')
            }
            
            package_json = base64.b64encode(str(package).encode('utf-8')).decode('utf-8')
            
            print(f"[CRYPTO] Hybrid PQC encryption completed")
            return package_json, key_id
            
        except Exception as e:
            raise Exception(f"Hybrid PQC encryption failed: {str(e)}")
    
    def hybrid_pqc_decrypt(self, ciphertext_b64: str, key_id: str) -> str:
        """
        Hybrid Post-Quantum Cryptography decryption
        """
        try:
            # Retrieve QKD key
            qkd_key = self._retrieve_qkd_key(key_id)
            
            # Unpackage the data
            package_json = base64.b64decode(ciphertext_b64).decode('utf-8')
            package = eval(package_json)  # Note: eval is unsafe, use json in production
            
            iv = base64.b64decode(package['iv'])
            ciphertext = base64.b64decode(package['ciphertext'])
            auth_tag = base64.b64decode(package['auth_tag'])
            encrypted_secret = base64.b64decode(package['encrypted_secret'])
            pqc_private_pem = base64.b64decode(package['pqc_private_key'])
            
            # Reconstruct PQC private key
            pqc_private_key = serialization.load_pem_private_key(
                pqc_private_pem,
                password=None
            )
            
            # Decrypt ephemeral secret with PQC private key
            ephemeral_secret = pqc_private_key.decrypt(
                encrypted_secret,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            # Derive same hybrid key
            combined_secret = qkd_key + ephemeral_secret
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'QuMail_Hybrid_Salt',
                iterations=100000,
            )
            hybrid_key = kdf.derive(combined_secret)
            
            # Decrypt with AES-GCM
            cipher = AES.new(hybrid_key, AES.MODE_GCM, nonce=iv)
            plaintext_bytes = cipher.decrypt_and_verify(ciphertext, auth_tag)
            plaintext = plaintext_bytes.decode('utf-8')
            
            print(f"[CRYPTO] Hybrid PQC decryption completed")
            return plaintext
            
        except Exception as e:
            raise Exception(f"Hybrid PQC decryption failed: {str(e)}")
    
    def fallback_encrypt(self, plaintext: str) -> Tuple[str, str]:
        """
        Fallback AES-256 encryption with static key
        Returns: (ciphertext_b64, key_id)
        """
        try:
            # Generate random IV
            iv = get_random_bytes(16)
            
            # Encrypt with AES-CBC using fallback key
            cipher = AES.new(self.fallback_key, AES.MODE_CBC, iv)
            plaintext_bytes = plaintext.encode('utf-8')
            padded_plaintext = pad(plaintext_bytes, AES.block_size)
            ciphertext = cipher.encrypt(padded_plaintext)
            
            # Combine IV + ciphertext
            combined = iv + ciphertext
            ciphertext_b64 = base64.b64encode(combined).decode('utf-8')
            
            print(f"[CRYPTO] Fallback AES encryption completed")
            return ciphertext_b64, "fallback_static_key"
            
        except Exception as e:
            raise Exception(f"Fallback encryption failed: {str(e)}")
    
    def fallback_decrypt(self, ciphertext_b64: str, key_id: str) -> str:
        """
        Fallback AES-256 decryption with static key
        """
        try:
            combined = base64.b64decode(ciphertext_b64)
            
            # Split IV and ciphertext
            iv = combined[:16]
            ciphertext = combined[16:]
            
            # Decrypt with AES-CBC using fallback key
            cipher = AES.new(self.fallback_key, AES.MODE_CBC, iv)
            padded_plaintext = cipher.decrypt(ciphertext)
            plaintext_bytes = unpad(padded_plaintext, AES.block_size)
            plaintext = plaintext_bytes.decode('utf-8')
            
            print(f"[CRYPTO] Fallback AES decryption completed")
            return plaintext
            
        except Exception as e:
            raise Exception(f"Fallback decryption failed: {str(e)}")
    
    def encrypt_message(self, plaintext: str, mode: CryptoMode) -> Tuple[str, str]:
        """
        Encrypt a message using the specified cryptographic mode
        Returns: (ciphertext_b64, key_id)
        """
        if mode == CryptoMode.QUANTUM_OTP:
            return self.quantum_otp_encrypt(plaintext)
        elif mode == CryptoMode.QUANTUM_AES:
            return self.quantum_aes_encrypt(plaintext)
        elif mode == CryptoMode.HYBRID_PQC:
            return self.hybrid_pqc_encrypt(plaintext)
        elif mode == CryptoMode.FALLBACK:
            return self.fallback_encrypt(plaintext)
        else:
            raise ValueError(f"Unsupported crypto mode: {mode}")
    
    def decrypt_message(self, ciphertext_b64: str, mode: CryptoMode, key_id: str) -> str:
        """
        Decrypt a message using the specified cryptographic mode
        """
        if mode == CryptoMode.QUANTUM_OTP:
            return self.quantum_otp_decrypt(ciphertext_b64, key_id)
        elif mode == CryptoMode.QUANTUM_AES:
            return self.quantum_aes_decrypt(ciphertext_b64, key_id)
        elif mode == CryptoMode.HYBRID_PQC:
            return self.hybrid_pqc_decrypt(ciphertext_b64, key_id)
        elif mode == CryptoMode.FALLBACK:
            return self.fallback_decrypt(ciphertext_b64, key_id)
        else:
            raise ValueError(f"Unsupported crypto mode: {mode}")

# Test function
def test_crypto_engine():
    """Test all cryptographic modes"""
    print("Testing QuMail Crypto Engine...")
    
    engine = QuMailCryptoEngine()
    test_message = "Hello, this is a quantum-secure test message! 🔐"
    
    for mode in CryptoMode:
        try:
            print(f"\nTesting {mode.value}...")
            ciphertext, key_id = engine.encrypt_message(test_message, mode)
            print(f"Encrypted: {ciphertext[:50]}...")
            
            decrypted = engine.decrypt_message(ciphertext, mode, key_id)
            print(f"Decrypted: {decrypted}")
            
            assert decrypted == test_message, f"Decryption failed for {mode.value}"
            print(f"✅ {mode.value} test passed")
            
        except Exception as e:
            print(f"❌ {mode.value} test failed: {e}")

if __name__ == '__main__':
    test_crypto_engine()