"""Web application security testing tools.

This module provides interfaces to advanced web application security scanners
including SQLMap, OWASP ZAP, testssl.sh, Nuclei, retire.js, and security headers checker.
"""

from typing import Dict, Any

from kali_mcp_server.core import execute_in_container


async def sqlmap_scan(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run SQLMap SQL injection vulnerability scanner.

    SQLMap automates the detection and exploitation of SQL injection flaws
    in web applications and database servers.

    Args:
        args: Dictionary containing:
            - target (str): Target URL to test
            - level (int, optional): Test level 1-5 (thoroughness), default: 1
            - risk (int, optional): Risk level 1-3 (invasiveness), default: 1
            - data (str, optional): POST data string (e.g., "user=admin&pass=test")

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): SQLMap output with vulnerabilities found
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await sqlmap_scan({
        ...     "target": "http://localhost:8080/login",
        ...     "data": "username=admin&password=pass",
        ...     "level": 2
        ... })
    """
    target = args["target"]
    level = args.get("level", 1)
    risk = args.get("risk", 1)
    data = args.get("data")

    cmd = [
        "sqlmap",
        "-u",
        target,
        "--level",
        str(level),
        "--risk",
        str(risk),
        "--batch",  # Non-interactive mode
        "--answers=Y",  # Auto-answer yes to prompts
    ]

    if data:
        cmd.extend(["--data", data])

    return await execute_in_container(cmd, network_mode="bridge")


async def zap_scan(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run OWASP ZAP web application security scanner.

    OWASP ZAP (Zed Attack Proxy) is a comprehensive web application security
    scanner that can find vulnerabilities like XSS, CSRF, and more.

    Args:
        args: Dictionary containing:
            - target (str): Target URL to scan
            - scan_type (str, optional): "baseline" (quick), "full" (thorough), or "api"

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): ZAP scan report
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await zap_scan({
        ...     "target": "http://localhost:3000",
        ...     "scan_type": "baseline"
        ... })
    """
    target = args["target"]
    scan_type = args.get("scan_type", "baseline")

    if scan_type == "baseline":
        cmd = ["zap-baseline.py", "-t", target, "-I"]  # -I for inline report
    elif scan_type == "api":
        cmd = ["zap-api-scan.py", "-t", target, "-f", "openapi", "-I"]
    else:  # full scan
        cmd = ["zap-full-scan.py", "-t", target, "-I"]

    return await execute_in_container(cmd, network_mode="bridge")


async def testssl_scan(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run testssl.sh SSL/TLS configuration and vulnerability scanner.

    testssl.sh is a tool to check SSL/TLS configurations, cipher suites,
    protocol support, and known vulnerabilities like BEAST, POODLE, etc.

    Args:
        args: Dictionary containing:
            - target (str): Target hostname:port or URL
            - checks (str, optional): Specific checks to run (e.g., "heartbleed", "ccs")

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): Detailed SSL/TLS analysis
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await testssl_scan({"target": "example.com:443"})
    """
    target = args["target"]
    checks = args.get("checks")

    cmd = ["testssl.sh", "--color", "0"]  # No color for clean output

    if checks:
        cmd.append(f"--{checks}")

    cmd.append(target)

    return await execute_in_container(cmd, network_mode="bridge")


async def nuclei_scan(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run Nuclei template-based vulnerability scanner.

    Nuclei is a fast scanner that uses community-contributed templates
    to detect various security vulnerabilities and misconfigurations.

    Args:
        args: Dictionary containing:
            - target (str): Target URL to scan
            - templates (str, optional): Comma-separated template tags
                (e.g., "cves,misconfigurations,exposures")
            - severity (str, optional): Filter by severity
                (e.g., "critical,high,medium,low,info")

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - stdout (str): Vulnerabilities found
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await nuclei_scan({
        ...     "target": "http://localhost:8080",
        ...     "templates": "cves,misconfigurations",
        ...     "severity": "critical,high"
        ... })
    """
    target = args["target"]
    templates = args.get("templates")
    severity = args.get("severity")

    cmd = ["nuclei", "-u", target, "-silent"]

    if templates:
        for template in templates.split(","):
            cmd.extend(["-tags", template.strip()])

    if severity:
        cmd.extend(["-severity", severity])

    return await execute_in_container(cmd, network_mode="bridge")


async def retirejs_scan(args: Dict[str, Any]) -> Dict[str, Any]:
    """Scan for vulnerable JavaScript libraries using retire.js.

    retire.js detects the use of JavaScript libraries with known vulnerabilities
    by analyzing loaded scripts.

    Args:
        args: Dictionary containing:
            - target (str): Target URL to scan (must start with http/https)

    Returns:
        Dictionary with scan results:
            - success (bool): Execution status
            - vulnerabilities (str): JSON output of found vulnerabilities
            - stdout (str): Scan output
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await retirejs_scan({"target": "http://localhost:3000"})
    """
    target = args["target"]

    # For URLs, download the site first then scan
    if target.startswith("http"):
        # Download site content
        download_cmd = ["wget", "-r", "-l", "1", "-P", "/tmp/retire-scan", target]
        await execute_in_container(download_cmd, network_mode="bridge")

        # Scan downloaded content
        cmd = ["retire", "--outputformat", "json", "--outputpath", "/tmp/retire.json"]
        cmd.extend(["--path", "/tmp/retire-scan"])
    else:
        # Scan local path
        cmd = ["retire", "--outputformat", "json", "--path", target]

    result = await execute_in_container(cmd, network_mode="bridge")

    # Try to read JSON output for structured results
    try:
        json_result = await execute_in_container(
            ["cat", "/tmp/retire.json"], network_mode="bridge"
        )
        if "stdout" in json_result and json_result["stdout"]:
            return {"success": True, "vulnerabilities": json_result["stdout"]}
    except Exception:
        pass

    return result


async def security_headers_check(args: Dict[str, Any]) -> Dict[str, Any]:
    """Check HTTP security headers configuration.

    Analyzes HTTP response headers to identify missing or misconfigured
    security headers like CSP, HSTS, X-Frame-Options, etc.

    Args:
        args: Dictionary containing:
            - target (str): Target URL to check

    Returns:
        Dictionary with analysis results:
            - success (bool): Execution status
            - stdout (str): Security headers analysis report
            - stderr (str): Error messages
            - exit_code (int): Command exit code

    Example:
        >>> result = await security_headers_check({"target": "http://localhost:8080"})
    """
    target = args["target"]

    # Python script to fetch and analyze headers
    script = f"""
import subprocess
import json

# Critical security headers to check
SECURITY_HEADERS = {{
    'Strict-Transport-Security': 'Enforces HTTPS connections',
    'Content-Security-Policy': 'Prevents XSS and injection attacks',
    'X-Frame-Options': 'Prevents clickjacking',
    'X-Content-Type-Options': 'Prevents MIME sniffing',
    'X-XSS-Protection': 'Legacy XSS protection',
    'Referrer-Policy': 'Controls referrer information',
    'Permissions-Policy': 'Controls browser features',
}}

try:
    # Fetch headers using curl
    result = subprocess.run(
        ['curl', '-I', '-s', '{target}'],
        capture_output=True,
        text=True
    )

    # Parse headers
    headers = {{}}
    for line in result.stdout.split('\\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            headers[key.strip().lower()] = value.strip()

    # Analyze security headers
    print("=== Security Headers Analysis ===\\n")

    present = []
    missing = []

    for header, description in SECURITY_HEADERS.items():
        header_lower = header.lower()
        if header_lower in headers:
            print(f"✓ {{header}}: {{headers[header_lower]}}")
            present.append(header)
        else:
            print(f"✗ MISSING: {{header}} - {{description}}")
            missing.append(header)

    print(f"\\n=== Summary ===")
    print(f"Present: {{len(present)}}/{{len(SECURITY_HEADERS)}}")
    print(f"Missing: {{len(missing)}}/{{len(SECURITY_HEADERS)}}")

    if missing:
        print(f"\\n⚠️  Missing critical headers: {{', '.join(missing)}}")
    else:
        print(f"\\n✓ All security headers present!")

except Exception as e:
    print(f"Error: {{e}}")
"""

    return await execute_in_container(["python3", "-c", script], network_mode="bridge")
