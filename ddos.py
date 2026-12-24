"""Demonstrate a rolling TCP connection-rate counter on a local test port."""

from __future__ import annotations

import argparse
import socket
import time
from collections import deque


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--threshold", type=int, default=5)
    parser.add_argument("--window", type=float, default=10.0)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    if args.threshold < 1:
        parser.error("--threshold must be at least 1")
    if args.window <= 0:
        parser.error("--window must be greater than 0")
    return args


def main() -> None:
    args = parse_args()
    arrivals: deque[float] = deque()
    print(
        f"Local rate demo listening on {args.host}:{args.port}; "
        f"threshold={args.threshold} connections/{args.window:g}s. "
        "Press Ctrl-C to stop."
    )

    addresses = socket.getaddrinfo(
        args.host, args.port, type=socket.SOCK_STREAM
    )
    family, socket_type, protocol, _, address = addresses[0]
    with socket.socket(family, socket_type, protocol) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(address)
        server.listen(5)

        while True:
            client, address = server.accept()
            with client:
                now = time.monotonic()
                arrivals.append(now)
                while arrivals and now - arrivals[0] > args.window:
                    arrivals.popleft()

                rate = len(arrivals)
                print(f"Accepted {address[0]}:{address[1]}; {rate} in current window")
                if rate >= args.threshold:
                    print("Rate threshold reached; this demo does not block or mitigate traffic.")
                client.sendall(b"Local connection-rate demo.\n")


if __name__ == "__main__":
    main()
