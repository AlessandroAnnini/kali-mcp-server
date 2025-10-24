"""Network scanning and reconnaissance tools.

This module provides interfaces to network security tools like Nmap, Nikto, and DIRB.
"""

from typing import Dict, Any

from kali_mcp_server.core import execute_in_container


async def run_nmap(args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute an Nmap network scan.

    Nmap is a network discovery and security auditing tool. It can discover hosts,
    services, operating systems, and identify potential security issues.

    Args:
        args: Dictionary containing:
            - target (str): IP address, hostname, or network (e.g., "192.168.1.1", "example.com")
            - scan_type (str, optional): Type of scan - "quick", "full", or "stealth"
            - ports (str, optional): Port specification (e.g., "80,443" or "1-1000")

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): Scan output
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await run_nmap({"target": "192.168.1.1", "scan_type": "quick"})
        >>> print(result['stdout'])
    """
    target = args["target"]
    scan_type = args.get("scan_type", "quick")
    ports = args.get("ports", "")

    # Build nmap command based on scan type
    cmd = ["nmap"]

    if scan_type == "quick":
        # Fast scan of common ports
        cmd.extend(["-T4", "-F"])
    elif scan_type == "full":
        # Comprehensive scan with service/OS detection
        cmd.extend(["-T4", "-A", "-v"])
    elif scan_type == "stealth":
        # SYN stealth scan, slower but more covert
        cmd.extend(["-sS", "-T2"])

    # Add port specification if provided
    if ports:
        cmd.extend(["-p", ports])

    cmd.append(target)

    # Network scans require elevated capabilities
    return await execute_in_container(cmd, privileged=True)


async def run_nikto(args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a Nikto web server vulnerability scan.

    Nikto is a web server scanner that tests for dangerous files, outdated versions,
    and security misconfigurations.

    Args:
        args: Dictionary containing:
            - target (str): Target URL (e.g., "http://example.com")
            - options (str, optional): Additional Nikto command-line options

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): Scan output with vulnerabilities found
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await run_nikto({"target": "http://localhost:8080"})
    """
    target = args["target"]
    options = args.get("options", "")

    cmd = ["nikto", "-h", target]

    if options:
        cmd.extend(options.split())

    return await execute_in_container(cmd)


async def run_dirb(args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a DIRB directory and file brute-force scan.

    DIRB is a web content scanner that looks for hidden directories and files
    by brute-forcing with a wordlist.

    Args:
        args: Dictionary containing:
            - target (str): Target URL (e.g., "http://example.com")
            - wordlist (str, optional): Path to wordlist file
                Default: /usr/share/dirb/wordlists/common.txt

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): Found directories and files
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await run_dirb({"target": "http://localhost:3000"})
    """
    target = args["target"]
    wordlist = args.get("wordlist", "/usr/share/dirb/wordlists/common.txt")

    cmd = ["dirb", target, wordlist]

    return await execute_in_container(cmd)
