import socket

from tcp_protocol import recv_json_with_marker, recv_until_marker, send_json_with_marker


def test_recv_until_marker_handles_chunked_json():
    left, right = socket.socketpair()
    try:
        left.sendall(b'{"alpha": ')
        left.sendall(b'"bravo"}<END>{"ignored": true}')

        raw = recv_until_marker(right)

        assert raw == '{"alpha": "bravo"}'
    finally:
        left.close()
        right.close()


def test_send_and_recv_json_with_marker_roundtrip():
    left, right = socket.socketpair()
    try:
        payload = {"status": "success", "message": "안전 분석 완료"}

        send_json_with_marker(left, payload)
        result = recv_json_with_marker(right)

        assert result == payload
    finally:
        left.close()
        right.close()
