# Docker Testing Setup for pystalkd IPv6/IPv4

This guide explains how to set up and test the pystalkd library with IPv6/IPv4 support using Docker.

## Features

- **Automatic Protocol Detection**: Automatically detects IPv6 vs IPv4 based on host address
- **Backward Compatibility**: Existing IPv4 code continues to work unchanged
- **Docker Support**: Tested with Docker containers
- **Job Operations**: Full support for job creation, processing, and deletion
- **Server Communication**: Stats, tubes, and connection management

## Quick Start

### 1. Set up Docker Container

Create a beanstalkd Docker container for testing:

```bash
# Pull and run the beanstalkd container
docker run -d --name beanstalk-test -p 1130:11300 schickling/beanstalkd

# Verify the container is running
docker ps | grep beanstalk-test
```

### 2. Run Tests

Test the IPv6/IPv4 functionality:

```bash
# Run comprehensive tests
python test_docker_simple.py
```

This will test:
- Docker container connectivity
- Protocol detection (IPv4/IPv6)
- Job operations (create/process/delete)
- Server communication

### 3. Quick Connectivity Check

If you need to troubleshoot:

```bash
# Check if container is accessible
python check_docker.py
```

## Usage Examples

### Basic IPv4 Connection
```python
from pystalkd import Beanstalkd

conn = Beanstalkd.Connection('127.0.0.1', 11300)
print(f"Protocol: {'IPv6' if conn._socket_protocol == socket.AF_INET6 else 'IPv4'}")
# Output: Protocol: IPv4
```

### Basic IPv6 Connection
```python
from pystalkd import Beanstalkd

conn = Beanstalkd.Connection('::1', 11300)
print(f"Protocol: {'IPv6' if conn._socket_protocol == socket.AF_INET6 else 'IPv4'}")
# Output: Protocol: IPv6
```

### Job Operations
```python
from pystalkd import Beanstalkd

# Both IPv4 and IPv6 work the same way
conn = Beanstalkd.Connection('127.0.0.1', 11300)  # or '::1'
conn.use('my_tube')
job_id = conn.put('job data')
job = conn.reserve(1)
if job:
    print(f"Processed: {job.body}")
    job.delete()
conn.close()
```

## Protocol Detection

The library automatically detects the appropriate protocol:

| Host | Protocol | Socket Family |
|------|----------|---------------|
| `127.0.0.1` | IPv4 | `AF_INET` |
| `localhost` | IPv4 | `AF_INET` |
| `::1` | IPv6 | `AF_INET6` |
| `[::1]` | IPv6 | `AF_INET6` |
| `2001:db8::1` | IPv6 | `AF_INET6` |

## Requirements

- Python 3.6+
- Docker
- beanstalkd Docker image (`schickling/beanstalkd`)

## License

MIT License - see LICENSE file for details. 