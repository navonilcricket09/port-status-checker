import socket
import unittest
from unittest.mock import patch
from port_checker import scan, check_port


class PortTests(unittest.TestCase):
    def test_open(self):
        with socket.socket() as server:
            server.bind(('127.0.0.1', 0))
            server.listen()
            port = server.getsockname()[1]
            self.assertEqual(scan('127.0.0.1', port, port), [(port, 'OPEN')])

    def test_closed(self):
        with patch('socket.create_connection', side_effect=ConnectionRefusedError):
            self.assertEqual(check_port('127.0.0.1', 8080), 'CLOSED')

    def test_timeout(self):
        with patch('socket.create_connection', side_effect=TimeoutError):
            self.assertEqual(check_port('127.0.0.1', 8080), 'POSSIBLY FILTERED')

    def test_validation(self):
        for args in [('192.0.2.1', 1, 2), ('127.0.0.1', 0, 2), ('127.0.0.1', 1, 101)]:
            with self.assertRaises(ValueError):
                scan(*args)


if __name__ == '__main__':
    unittest.main()
