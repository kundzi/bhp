import sys
import socket
import threading

HEX_FILTER: str = "".join(
    [len(repr(chr(i))) == 3 and chr(i) or "." for i in range(256)]
)


def hexdump(src, length=16, show=True):
    """
    Example output:
    ~ hexdump('1234567890abcdefghklmnj12345678901234567890')
        0000 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66  1234567890abcdef
        0010 67 68 6b 6c 6d 6e 6a 31 32 33 34 35 36 37 38 39  ghklmnj123456789
        0020 30 31 32 33 34 35 36 37 38 39 30                 01234567890
    """
    if isinstance(src, bytes):
        src = src.decode()
    result = list()

    for i in range(0, len(src), length):
        word = str(src[i : i + length])
        printable = word.translate(HEX_FILTER)
        hexa = " ".join([f"{ord(c):02x}" for c in word])
        hexwidth = length * 3
        # Format: {offset:4 hex digits} {hex bytes:left-aligned, padded to hexwidth} {ascii}
        result.append(f"{i:04x} {hexa:<{hexwidth}} {printable}")

    if show:
        for line in result:
            print(line)
    else:
        return result


def receive_from(connection):
    buffer = b""
    connection.settimeout(5)
    try:
        while True:
            data = connection.recv(4096)
            if not data:
                break
            buffer += data
    except Exception as e:
        print(e)
    return buffer


def request_handler(buffer):
    # todo: modify request
    return buffer


def response_handler(buffer):
    # todo: modify response
    return buffer


def proxy_handler(client_socket, remote_host, remote_port, receive_first):
    remote_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    remote_socket.connect((remote_host, remote_port))

    if receive_first:
        remote_buffer = receive_from(remote_socket)
        hexdump(remote_buffer)
        remote_buffer = response_handler(remote_buffer)
        if len(remote_buffer):
            print(f"[<==] Sending {len(remote_buffer)} bytes to localhost")
            client_socket.send(remote_buffer)

    while True:
        local_buffer = receive_from(client_socket)
        if len(local_buffer):
            print(f"[==>] Received {len(local_buffer)} bytes from localhost")
            hexdump(local_buffer)

            local_buffer = request_handler(local_buffer)
            remote_socket.send(local_buffer)
            print("[==>] Sent to remote.")

        remote_buffer = receive_from(remote_socket)
        if len(remote_buffer):
            print(f"[<==] Received {len(remote_buffer)} bytes from remote")
            hexdump(remote_buffer)

            remote_buffer = response_handler(remote_buffer)
            client_socket.send(remote_buffer)
            print("[<==] Sent to localhost.")

        if not len(remote_buffer) or not len(local_buffer):
            print("[*] No more data. Closing connections.")
            client_socket.close()
            remote_socket.close()
            break
