"""Mullvad VPN management tools.

This module provides interfaces to manage Mullvad VPN connections for
anonymous and secure security testing.
"""

import os
from typing import Dict, Any

from kali_mcp_server.core import execute_in_container


async def vpn_connect(args: Dict[str, Any]) -> Dict[str, Any]:
    """Connect to Mullvad VPN with optional server selection.

    Establishes a VPN connection through Mullvad, optionally configuring
    the account, server location, and protocol. Uses environment variables
    from .env file for default settings.

    Args:
        args: Dictionary containing:
            - server (str, optional): Server location code (e.g., "se", "nl ams")
                Defaults to MULLVAD_DEFAULT_SERVER from .env or "se"
            - protocol (str, optional): VPN protocol - "wireguard" or "openvpn"
                Defaults to MULLVAD_DEFAULT_PROTOCOL from .env or "wireguard"

    Returns:
        Dictionary with connection results:
            - success (bool): Overall operation status
            - results (list): List of command results for each configuration step

    Environment Variables:
        - MULLVAD_ACCOUNT_NUMBER: Your Mullvad account number (16 digits)
        - MULLVAD_DEFAULT_SERVER: Default server location (default: "se")
        - MULLVAD_DEFAULT_PROTOCOL: Default protocol (default: "wireguard")

    Example:
        >>> result = await vpn_connect({"server": "nl ams", "protocol": "wireguard"})
    """
    server = args.get("server", os.getenv("MULLVAD_DEFAULT_SERVER", "se"))
    protocol = args.get("protocol", os.getenv("MULLVAD_DEFAULT_PROTOCOL", "wireguard"))

    commands = []

    # Configure account if available in environment
    mullvad_account = os.getenv("MULLVAD_ACCOUNT_NUMBER")
    if mullvad_account:
        commands.append(["mullvad", "account", "login", mullvad_account])

    # Security: enable lockdown mode and allow LAN
    commands.append(["mullvad", "lockdown-mode", "set", "on"])
    commands.append(["mullvad", "lan", "set", "allow"])

    # Set VPN protocol
    if protocol == "openvpn":
        commands.append(["mullvad", "relay", "set", "tunnel-protocol", "openvpn"])
    else:
        commands.append(["mullvad", "relay", "set", "tunnel-protocol", "wireguard"])

    # Set server location and connect
    commands.append(["mullvad", "relay", "set", "location"] + server.split())
    commands.append(["mullvad", "connect"])

    # Execute all configuration commands
    results = []
    for cmd in commands:
        result = await execute_in_container(cmd, network_mode="host", privileged=True)
        results.append({"command": " ".join(cmd), "result": result})

    return {"success": True, "results": results}


async def vpn_disconnect(args: Dict[str, Any]) -> Dict[str, Any]:
    """Disconnect from Mullvad VPN.

    Safely disconnects the active VPN connection, returning to normal
    network connectivity.

    Args:
        args: Dictionary (no parameters required)

    Returns:
        Dictionary with disconnection results:
            - success (bool): Execution status
            - stdout (str): Command output
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await vpn_disconnect({})
    """
    return await execute_in_container(
        ["mullvad", "disconnect"], network_mode="host", privileged=True
    )


async def vpn_status(args: Dict[str, Any]) -> Dict[str, Any]:
    """Check current VPN connection status.

    Retrieves the current status of the Mullvad VPN connection, including
    connection state, server location, and IP address.

    Args:
        args: Dictionary containing:
            - verbose (bool, optional): If True, show detailed status information

    Returns:
        Dictionary with status information:
            - success (bool): Execution status
            - stdout (str): Status output (connection state, server, IP)
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await vpn_status({"verbose": True})
        >>> print(result['stdout'])
    """
    verbose = args.get("verbose", False)
    cmd = ["mullvad", "status"]

    if verbose:
        cmd.append("-v")

    return await execute_in_container(cmd, network_mode="host", privileged=True)
