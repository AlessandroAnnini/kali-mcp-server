"""Security tool implementations for Kali MCP Server."""

from .network_tools import run_nmap, run_nikto, run_dirb
from .web_tools import (
    sqlmap_scan,
    zap_scan,
    testssl_scan,
    nuclei_scan,
    retirejs_scan,
    security_headers_check,
)
from .vpn_tools import vpn_connect, vpn_disconnect, vpn_status
from .jwt_tools import jwt_decode, jwt_security_test

__all__ = [
    # Network tools
    "run_nmap",
    "run_nikto",
    "run_dirb",
    # Web application tools
    "sqlmap_scan",
    "zap_scan",
    "testssl_scan",
    "nuclei_scan",
    "retirejs_scan",
    "security_headers_check",
    # VPN tools
    "vpn_connect",
    "vpn_disconnect",
    "vpn_status",
    # JWT tools
    "jwt_decode",
    "jwt_security_test",
]
