"""TCP port status checker for an authorized local lab."""
import errno
import ipaddress
import socket
from datetime import datetime, timezone
from pathlib import Path


def check_port(host, port, timeout=3.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return 'OPEN'
    except ConnectionRefusedError:
        return 'CLOSED'
    except TimeoutError:
        return 'POSSIBLY FILTERED'
    except OSError as exc:
        if exc.errno in (errno.ECONNREFUSED, 10061):
            return 'CLOSED'
        if exc.errno in (errno.ETIMEDOUT, 10060):
            return 'POSSIBLY FILTERED'
        return 'ERROR: ' + str(exc)


def scan(host, start, end, timeout=3.0):
    address = ipaddress.ip_address(host)
    if not address.is_loopback:
        raise ValueError('This lab edition accepts loopback addresses only (127.0.0.1 or ::1).')
    if not 1 <= start <= end <= 65535 or end - start > 99:
        raise ValueError('Choose a valid range of at most 100 ports.')
    if not 0.1 <= timeout <= 5:
        raise ValueError('Timeout must be between 0.1 and 5 seconds.')
    return [(port, check_port(str(address), port, timeout)) for port in range(start, end + 1)]


def main():
    print('TCP PORT STATUS CHECKER | LOCAL LAB')
    try:
        host = input('Target IP [127.0.0.1]: ').strip() or '127.0.0.1'
        start = int(input('Starting port: '))
        end = int(input('Ending port: '))
        timeout = float(input('Timeout seconds [3.0]: ') or '3.0')
        results = scan(host, start, end, timeout)
    except (ValueError, EOFError) as exc:
        print('Invalid input:', exc)
        return
    now = datetime.now(timezone.utc)
    lines = [f'TCP PORT STATUS CHECKER | {now.isoformat()}', f'Target: {host} | Timeout: {timeout}s', f'{"PORT":<10}STATUS', '-' * 35]
    lines.extend(f'{port:<10}{status}' for port, status in results)
    lines.append('Timeouts suggest possible filtering; they do not prove it.')
    for status in ('OPEN', 'CLOSED', 'POSSIBLY FILTERED'):
        lines.append(f'{status}: {sum(s == status for _, s in results)}')
    lines.append(f'ERROR: {sum(s.startswith("ERROR") for _, s in results)}')
    output = '\n'.join(lines)
    print(output)
    folder = Path(__file__).resolve().parent / 'logs'
    folder.mkdir(exist_ok=True)
    path = folder / now.strftime('scan_%Y%m%d_%H%M%S_%f.txt')
    path.write_text(output + '\n', encoding='utf-8')
    print('Log saved:', path.name)


if __name__ == '__main__':
    main()
