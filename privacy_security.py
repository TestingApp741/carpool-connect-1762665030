import os
import json
import logging
from cryptography.fernet import Fernet
from flask import Blueprint, request, jsonify

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = 'data'
SECURITY_FILE = os.path.join(DATA_DIR, 'security.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Blueprint for privacy and security
privacy_security_bp = Blueprint('privacy_security', __name__)

class PrivacySecurityService:
    """Service for handling privacy and security measures."""

    def __init__(self):
        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)

    def load_or_generate_key(self) -> bytes:
        """Load the encryption key from a file or generate a new one."""
        if os.path.exists(SECURITY_FILE):
            with open(SECURITY_FILE, 'rb') as file:
                return file.read()
        else:
            key = Fernet.generate_key()
            with open(SECURITY_FILE, 'wb') as file:
                file.write(key)
            return key

    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data."""
        try:
            encrypted_data = self.cipher.encrypt(data.encode())
            return encrypted_data.decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise

    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data."""
        try:
            decrypted_data = self.cipher.decrypt(encrypted_data.encode())
            return decrypted_data.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise

    def compliance_check(self, user_data: dict) -> bool:
        """Check compliance with data protection regulations."""
        # Example compliance check for GDPR
        required_fields = ['email', 'name']
        for field in required_fields:
            if field not in user_data:
                logger.warning(f"Compliance check failed: Missing {field}")
                return False
        logger.info("Compliance check passed.")
        return True

    def security_audit(self) -> dict:
        """Perform a security audit and return findings."""
        # Placeholder for actual audit logic
        findings = {
            "encryption_status": "Enabled",
            "data_storage": "Secure",
            "compliance": "GDPR Compliant"
        }
        logger.info("Security audit completed.")
        return findings

@privacy_security_bp.route('/encrypt', methods=['POST'])
def encrypt_endpoint():
    """Endpoint to encrypt user data."""
    data = request.json.get('data')
    if not data:
        return jsonify({"error": "No data provided."}), 400

    service = PrivacySecurityService()
    encrypted_data = service.encrypt_data(data)
    return jsonify({"encrypted_data": encrypted_data}), 200

@privacy_security_bp.route('/decrypt', methods=['POST'])
def decrypt_endpoint():
    """Endpoint to decrypt user data."""
    encrypted_data = request.json.get('encrypted_data')
    if not encrypted_data:
        return jsonify({"error": "No encrypted data provided."}), 400

    service = PrivacySecurityService()
    try:
        decrypted_data = service.decrypt_data(encrypted_data)
        return jsonify({"decrypted_data": decrypted_data}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@privacy_security_bp.route('/compliance_check', methods=['POST'])
def compliance_check_endpoint():
    """Endpoint to check compliance with data protection regulations."""
    user_data = request.json
    service = PrivacySecurityService()
    is_compliant = service.compliance_check(user_data)
    return jsonify({"compliant": is_compliant}), 200

@privacy_security_bp.route('/security_audit', methods=['GET'])
def security_audit_endpoint():
    """Endpoint to perform a security audit."""
    service = PrivacySecurityService()
    findings = service.security_audit()
    return jsonify(findings), 200