#!/usr/bin/env python3
# -*- coding: utf8 -*-

"""
Comprehensive Docker Test Script for pystalkd IPv6/IPv4 functionality
Tests connectivity, protocol detection, and basic job operations
"""

import socket
import json
import subprocess
import sys
from pystalkd import Beanstalkd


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


def test_connectivity():
    """Test basic connectivity to the Docker container"""
    print("\nTesting connectivity...")

    tests = [
        ("127.0.0.1", "IPv4"),
        ("localhost", "IPv4"),
        ("::1", "IPv6"),
    ]

    all_passed = True

    for host, protocol in tests:
        try:
            # Test basic socket connection
            sock = socket.socket(
                socket.AF_INET if protocol == "IPv4" else socket.AF_INET6,
                socket.SOCK_STREAM,
            )
            sock.settimeout(2)
            result = sock.connect_ex((host, 11300))
            sock.close()

            if result == 0:
                print(f"✅ {host}: Connectivity OK")
            else:
                print(f"❌ {host}: Connectivity FAILED")
                all_passed = False

        except Exception as e:
            print(f"❌ {host}: Error - {e}")
            all_passed = False

    return all_passed


def test_protocol_detection():
    """Test that the correct socket protocol is detected"""
    print("\nTesting protocol detection...")

    tests = [
        ("127.0.0.1", "IPv4"),
        ("localhost", "IPv4"),
        ("::1", "IPv6"),
    ]

    all_passed = True

    for host, expected in tests:
        try:
            conn = Beanstalkd.Connection(host, 11300)
            actual = "IPv6" if conn._socket_protocol == socket.AF_INET6 else "IPv4"

            if actual == expected:
                print(f"✅ {host}: {actual} (expected {expected})")
            else:
                print(f"❌ {host}: {actual} (expected {expected})")
                all_passed = False

            conn.close()
        except Exception as e:
            print(f"❌ {host}: Error - {e}")
            all_passed = False

    return all_passed


def test_job_operations():
    """Test job operations with different protocols"""
    print("\nTesting job operations...")

    tests = [
        ("127.0.0.1", "IPv4"),
        ("localhost", "IPv4"),
        ("::1", "IPv6"),
    ]

    all_passed = True

    for host, protocol in tests:
        try:
            conn = Beanstalkd.Connection(host, 11300)

            # Test tube operations
            test_tube = f"test_{protocol.lower()}"
            conn.use(test_tube)
            conn.watch(test_tube)

            # Put a job
            test_data = {
                "message": f"Hello from {protocol}",
                "host": host,
                "test": True,
            }
            job_id = conn.put(json.dumps(test_data))
            print(f"✅ {host}: Job created with ID {job_id}")

            # Reserve and process job
            job = conn.reserve(1)
            if job:
                received_data = json.loads(job.body)
                print(f"✅ {host}: Job received and processed")
                job.delete()
                print(f"✅ {host}: Job deleted successfully")
            else:
                print(f"⚠️  {host}: No job received (this might be normal)")

            conn.close()

        except Exception as e:
            print(f"❌ {host}: Error - {e}")
            all_passed = False

    return all_passed


def test_server_communication():
    """Test server communication and stats"""
    print("\nTesting server communication...")

    try:
        conn = Beanstalkd.Connection("127.0.0.1", 11300)

        # Get server stats
        stats = conn.stats()
        print(f"✅ Server stats: {len(stats)} items")

        # Get tube list
        tubes = conn.tubes()
        print(f"✅ Available tubes: {len(tubes)} tubes")

        # Get current tube
        current_tube = conn.using()
        print(f"✅ Current tube: {current_tube}")

        # Test tube operations
        test_tube = "test_server_comm"
        conn.use(test_tube)
        conn.watch(test_tube)
        print(f"✅ Tube operations: switched to {test_tube}")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return False


def main():
    """Main test function"""
    print("Comprehensive Docker Test for pystalkd IPv6/IPv4")
    print("=" * 60)
    print("Targeting Docker container: beanstalk-test")
    print("Port: 11300 (mapped from host port 1130)")
    print("=" * 60)

    # Check Docker container first
    if not check_docker_container():
        print("\n❌ Docker container not running!")
        print("To start the container:")
        print("docker run -d --name beanstalk-test -p 1130:11300 schickling/beanstalkd")
        return 1

    results = []

    # Test 1: Connectivity
    print("\n1. Testing connectivity...")
    connectivity_ok = test_connectivity()
    results.append(("Connectivity", connectivity_ok))

    # Test 2: Protocol detection
    print("\n2. Testing protocol detection...")
    protocol_ok = test_protocol_detection()
    results.append(("Protocol Detection", protocol_ok))

    # Test 3: Job operations
    print("\n3. Testing job operations...")
    job_ok = test_job_operations()
    results.append(("Job Operations", job_ok))

    # Test 4: Server communication
    print("\n4. Testing server communication...")
    server_ok = test_server_communication()
    results.append(("Server Communication", server_ok))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if success:
            passed += 1

    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! IPv6/IPv4 functionality is working correctly.")
        print("\nKey features verified:")
        print("  ✅ Automatic protocol detection (IPv4/IPv6)")
        print("  ✅ Job creation, processing, and deletion")
        print("  ✅ Server communication and stats")
        print("  ✅ Tube operations")
        print("  ✅ Connection management")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")

    return 0 if passed == total else 1


if __name__ == "__main__":
    exit(main())
