"""JWT (JSON Web Token) security testing tools.

This module provides tools for decoding, analyzing, and testing JWT tokens
for common security vulnerabilities.
"""

from typing import Dict, Any

from kali_mcp_server.core import execute_in_container


async def jwt_decode(args: Dict[str, Any]) -> Dict[str, Any]:
    """Decode and analyze a JWT token.

    Decodes a JWT token to reveal its header and payload, checks expiration,
    and optionally verifies the signature if a secret is provided.

    Args:
        args: Dictionary containing:
            - token (str): JWT token string to decode
            - verify (bool, optional): Attempt signature verification
            - secret (str, optional): Secret key for signature verification

    Returns:
        Dictionary with decoded token information:
            - success (bool): Execution status
            - stdout (str): Decoded header, payload, and expiration info
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await jwt_decode({
        ...     "token": "eyJhbGc...",
        ...     "verify": True,
        ...     "secret": "my-secret-key"
        ... })
        >>> print(result['stdout'])
    """
    token = args["token"]
    verify = args.get("verify", False)
    secret = args.get("secret", "")

    # Python script to decode and analyze JWT
    script = f"""
import jwt
import json
from datetime import datetime

token = "{token}"

try:
    # Decode without verification to see contents
    header = jwt.get_unverified_header(token)
    payload = jwt.decode(token, options={{"verify_signature": False}})

    print("=== JWT HEADER ===")
    print(json.dumps(header, indent=2))
    print("\\n=== JWT PAYLOAD ===")
    print(json.dumps(payload, indent=2))

    # Check expiration if present
    if "exp" in payload:
        exp_time = datetime.fromtimestamp(payload["exp"])
        print(f"\\nExpires: {{exp_time}}")
        print(f"Valid: {{exp_time > datetime.now()}}")

    # Verify signature if requested and secret provided
    if "{verify}" == "True" and "{secret}":
        try:
            jwt.decode(token, "{secret}", algorithms=["HS256"])
            print("\\n✓ Signature is valid")
        except:
            print("\\n✗ Invalid signature")

except Exception as e:
    print(f"Error: {{e}}")
"""

    return await execute_in_container(["python3", "-c", script])


async def jwt_security_test(args: Dict[str, Any]) -> Dict[str, Any]:
    """Test JWT token for common security vulnerabilities.

    Performs security tests on a JWT token including:
    - None algorithm attack (signature bypass)
    - Weak secret detection (brute-force common secrets)

    Args:
        args: Dictionary containing:
            - token (str): JWT token string to test
            - endpoint (str, optional): API endpoint to test against (future use)

    Returns:
        Dictionary with security test results:
            - success (bool): Execution status
            - stdout (str): Security test findings and recommendations
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await jwt_security_test({
        ...     "token": "eyJhbGc...",
        ...     "endpoint": "http://localhost:8080/api/auth"
        ... })
    """
    token = args["token"]
    endpoint = args.get("endpoint", "")

    # Python script to perform security tests
    script = f"""
import jwt
import json
import base64

token = "{token}"
endpoint = "{endpoint}"

try:
    header = jwt.get_unverified_header(token)
    payload = jwt.decode(token, options={{"verify_signature": False}})

    print("=== JWT SECURITY TESTS ===")
    print(f"Algorithm: {{header.get('alg')}}")

    # Test 1: None Algorithm Attack
    print("\\n[Test 1] None Algorithm Attack:")
    print("This attack attempts to bypass signature verification")
    none_header = header.copy()
    none_header["alg"] = "none"
    none_parts = [
        base64.urlsafe_b64encode(json.dumps(none_header).encode()).decode().rstrip("="),
        base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("="),
        ""
    ]
    print(f"None token: {{'.'.join(none_parts)[:60]}}...")

    # Test 2: Weak Secret Detection
    print("\\n[Test 2] Weak Secret Detection:")
    print("Testing common weak secrets...")
    weak_secrets = ["secret", "123456", "password", "admin", "test"]
    for secret in weak_secrets:
        try:
            jwt.decode(token, secret, algorithms=["HS256"])
            print(f"⚠️  Weak secret found: '{{secret}}'")
            break
        except:
            continue
    else:
        print("✓ No weak secrets found")

except Exception as e:
    print(f"Error: {{e}}")
"""

    return await execute_in_container(["python3", "-c", script])
