"""Docker container execution utilities.

This module provides a reusable interface for executing commands inside
Docker containers with configurable network modes and privileges.
"""

import asyncio
from typing import Dict, List, Any


async def execute_in_container(
    cmd: List[str],
    network_mode: str = "bridge",
    privileged: bool = False,
    image_name: str = "kali-mcp:latest",
    container_name: str = "kali-mcp-container",
) -> Dict[str, Any]:
    """Execute a command inside a Docker container.

    This function creates a temporary Docker container, executes the specified
    command, captures the output, and cleans up the container automatically.

    Args:
        cmd: List of command and arguments to execute (e.g., ["nmap", "-sV", "target"])
        network_mode: Docker network mode - "bridge", "host", or "none"
        privileged: If True, run container with --privileged flag for network operations
        image_name: Docker image to use for the container
        container_name: Name for the temporary container

    Returns:
        Dictionary containing:
            - success (bool): True if command executed successfully
            - stdout (str): Standard output from the command
            - stderr (str): Standard error from the command
            - exit_code (int): Exit code of the command
        Or on error:
            - error (str): Error message

    Example:
        >>> result = await execute_in_container(["nmap", "-F", "192.168.1.1"])
        >>> print(result['stdout'])
    """
    try:
        # Clean up any existing container with the same name
        try:
            cleanup_existing = await asyncio.create_subprocess_exec(
                "docker",
                "rm",
                "-f",
                container_name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            await cleanup_existing.communicate()
        except Exception:
            pass  # Container doesn't exist, that's fine

        # Build docker run command
        start_cmd = [
            "docker",
            "run",
            "-d",  # Detached mode
            "--rm",  # Auto-remove when stopped
            "--name",
            container_name,
        ]

        # Add privilege escalation if needed (for network scans, VPN, etc.)
        if privileged:
            # Use host network for network scanning and VPN operations
            start_cmd.extend(["--network", "host"])
            # Add necessary capabilities for network operations
            start_cmd.extend(["--cap-add", "NET_ADMIN", "--cap-add", "NET_RAW"])
            # Mount network interfaces for WiFi operations
            start_cmd.extend(["-v", "/sys/class/net:/sys/class/net"])
        else:
            # Use specified network mode for non-privileged operations
            start_cmd.extend(["--network", network_mode])

        # Keep container alive while we execute commands
        start_cmd.extend([image_name, "sleep", "300"])

        # Start the container
        proc = await asyncio.create_subprocess_exec(
            *start_cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout_start, stderr_start = await proc.communicate()

        # Check if container started successfully
        if proc.returncode != 0:
            error_msg = stderr_start.decode("utf-8", errors="ignore")
            return {"error": f"Failed to start container: {error_msg}"}

        # Wait for container to be fully ready
        await asyncio.sleep(2)

        # Execute the actual command inside the container
        exec_cmd = ["docker", "exec"]
        if privileged:
            exec_cmd.extend(["--user", "root"])
        exec_cmd.append(container_name)
        exec_cmd.extend(cmd)

        process = await asyncio.create_subprocess_exec(
            *exec_cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await process.communicate()

        # Cleanup: stop the container (gracefully handle if already stopped)
        try:
            cleanup_proc = await asyncio.create_subprocess_exec(
                "docker",
                "stop",
                container_name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            await cleanup_proc.communicate()
        except Exception:
            pass  # Container already stopped/removed

        return {
            "success": True,
            "stdout": stdout.decode("utf-8", errors="ignore"),
            "stderr": stderr.decode("utf-8", errors="ignore"),
            "exit_code": process.returncode,
        }

    except Exception as e:
        # Attempt cleanup on error
        try:
            cleanup_proc = await asyncio.create_subprocess_exec(
                "docker",
                "stop",
                container_name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            await cleanup_proc.communicate()
        except Exception:
            pass

        return {"error": f"Execution failed: {str(e)}"}
