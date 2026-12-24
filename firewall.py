"""Demonstrate an application-level TCP client IP allowlist on loopback."""

from __future__ import annotations

import argparse
import ipaddress
import socket
import socketserver


class AllowlistHandler(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        client_ip = self.client_address[0]
        if client_ip not in self.server.allowed_ips:
            print(f"Rejected client IP {client_ip}")
            return

        print(f"Accepted client IP {client_ip}")
        self.request.sendall(b"Application allowlist demo.\n")


class AllowlistServer(socketserver.TCPServer):
    allow_reuse_address = True

    def __init__(
        self,
        address: tuple[str, int],
        allowed_ips: set[str],
        address_family: int,
    ):
        self.allowed_ips = allowed_ips
        self.address_family = address_family
        super().__init__(address, AllowlistHandler)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument(
        "--allow-ip",
        action="append",
        default=None,
        help="allowed client IP; may be supplied more than once",
    )
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    try:
        args.allowed_ips = {
            str(ipaddress.ip_address(value))
            for value in (args.allow_ip or ["127.0.0.1"])
        }
    except ValueError as error:
        parser.error(str(error))
    addresses = socket.getaddrinfo(
        args.host, args.port, type=socket.SOCK_STREAM
    )
    args.address_family, _, _, _, address = addresses[0]
    args.bind_address = address
    return args


def main() -> None:
    args = parse_args()
    print(
        f"Application allowlist demo listening on {args.host}:{args.port}; "
        f"allowed clients: {', '.join(sorted(args.allowed_ips))}. "
        "Press Ctrl-C to stop."
    )
    with AllowlistServer(
        args.bind_address,
        args.allowed_ips,
        args.address_family,
    ) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
