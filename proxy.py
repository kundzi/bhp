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
