# Port Status Checker

A Python command-line utility for testing TCP connectivity in a local network lab. No third-party packages are needed.

## Run

```sh
python port_checker.py
```

Enter a loopback IP address, a port range of up to 100 ports, and a timeout in seconds. Results are printed and saved to `logs/`.

## Local demonstration

In a separate terminal, start a temporary HTTP server bound to loopback in an empty directory:

```sh
python -m http.server 8765 --bind 127.0.0.1
```

Run the checker with target `127.0.0.1`, start `8764`, end `8766`, and timeout `0.5`. Port 8765 should be open; adjacent ports should be closed if no other services are listening. Stop the server with Ctrl+C.

## Interpretation

- OPEN: TCP connection succeeded. This does not verify application-level health.
- CLOSED: connection refused.
- POSSIBLY FILTERED: connection timed out; packet filtering is one possible explanation.
- ERROR: another socket failure occurred.

This lab edition deliberately restricts targets to loopback. It does not identify service versions or prove firewall filtering.

## Tests

```sh
python -m unittest test_checker -v
```

The open-port test uses a real local socket. Refusal and timeout tests use simulated socket errors. The validation test checks invalid inputs.
