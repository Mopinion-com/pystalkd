#!/usr/bin/env python3
# -*- coding: utf8 -*-

"""
Docker Container Check Script
Check if the beanstalkd Docker container is accessible
"""

import socket
import subprocess
import sys


def check_docker_container():
    """Check if the Docker container is running"""
    print("Checking Docker container status...")

    try:
        result = subprocess.run(
            [
                "docker",
                "ps",
                "--filter",
                "name=beanstalk-test",
                "--format",
                "table {{.Names}}\t{{.Status}}\t{{.Ports}}",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        if "beanstalk-test" in result.stdout:
            print("✅ Docker container 'beanstalk-test' is running")
            print(result.stdout)
            return True
        else:
            print("❌ Docker container 'beanstalk-test' is not running")
            return False

    except subprocess.CalledProcessError as e:
        print(f"❌ Error checking Docker: {e}")
        return False


def test_connection(host, port=11300):
    """Test if we can connect to the beanstalkd port"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def test_ipv6_connection(host, port=11300):
    """Test if we can connect via IPv6"""
    try:
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def main():
    """Main check function"""
    print("Beanstalkd Docker Container Check")
    print("=" * 40)

    # Check Docker container
    container_running = check_docker_container()

    if not container_running:
        print("\nTo start the Docker container:")
        print("docker run -d --name beanstalk-test -p 1130:11300 schickling/beanstalkd")
        return

    # Test connections
    print("\nTesting connections...")

    # Test IPv4
    ipv4_ok = test_connection("127.0.0.1", 11300)
    if ipv4_ok:
        print("✅ IPv4 connection (127.0.0.1:11300) - OK")
    else:
        print("❌ IPv4 connection (127.0.0.1:11300) - FAILED")

    # Test localhost
    localhost_ok = test_connection("localhost", 11300)
    if localhost_ok:
        print("✅ localhost connection (localhost:11300) - OK")
    else:
        print("❌ localhost connection (localhost:11300) - FAILED")

    # Test IPv6
    ipv6_ok = test_ipv6_connection("::1", 11300)
    if ipv6_ok:
        print("✅ IPv6 connection (::1:11300) - OK")
    else:
        print("❌ IPv6 connection (::1:11300) - FAILED")

    # Summary
    print("\n" + "=" * 40)
    print("CONNECTION SUMMARY")
    print("=" * 40)

    connections = [
        ("IPv4 (127.0.0.1)", ipv4_ok),
        ("localhost", localhost_ok),
        ("IPv6 (::1)", ipv6_ok),
    ]

    for name, status in connections:
        status_text = "✅ OK" if status else "❌ FAILED"
        print(f"{status_text}: {name}")

    all_ok = all(status for _, status in connections)

    if all_ok:
        print("\n🎉 All connections working! You can now run the tests:")
        print("  python test_connections_docker.py")
        print("  python test_ipv6_docker.py")
    else:
        print("\n⚠️  Some connections failed. Check your Docker setup.")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
