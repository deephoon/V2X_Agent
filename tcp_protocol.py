import json
import socket
from typing import Any

END_MARKER = "<END>"


def recv_until_marker(sock: socket.socket, marker: str = END_MARKER) -> str:
    marker_bytes = marker.encode("utf-8")
    buffer = bytearray()

    while marker_bytes not in buffer:
        chunk = sock.recv(4096)
        if not chunk:
            break
        buffer.extend(chunk)

    raw_bytes = bytes(buffer).split(marker_bytes, 1)[0]
    return raw_bytes.decode("utf-8")


def send_json_with_marker(sock: socket.socket, payload: dict[str, Any], marker: str = END_MARKER) -> None:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") + marker.encode("utf-8")
    sock.sendall(data)


def recv_json_with_marker(sock: socket.socket, marker: str = END_MARKER) -> dict[str, Any]:
    raw = recv_until_marker(sock, marker)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print(f"[TCP] JSONDecodeError raw preview: {raw[:500]}", flush=True)
        raise
