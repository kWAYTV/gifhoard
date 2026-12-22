"""Minimal protobuf wire-format reader.

Discord stores favourites as a serialized protobuf. We only need to walk a few
fields, so a tiny reader beats pulling in the protobuf runtime and generated code.
"""

from collections.abc import Iterator
from dataclasses import dataclass

VARINT = 0
FIXED64 = 1
LENGTH_DELIMITED = 2
FIXED32 = 5


class WireFormatError(ValueError):
    """Raised when bytes are not valid protobuf wire format."""


@dataclass(frozen=True, slots=True)
class Field:
    number: int
    wire_type: int
    value: int | bytes


def read_varint(data: bytes, offset: int) -> tuple[int, int]:
    result = shift = 0
    while offset < len(data):
        byte = data[offset]
        offset += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, offset
        shift += 7
    raise WireFormatError("Truncated varint")


def iter_fields(data: bytes) -> Iterator[Field]:
    offset = 0
    while offset < len(data):
        key, offset = read_varint(data, offset)
        number, wire_type = key >> 3, key & 0x7
        value, offset = _read_value(data, offset, wire_type)
        yield Field(number, wire_type, value)


def _read_value(data: bytes, offset: int, wire_type: int) -> tuple[int | bytes, int]:
    if wire_type == VARINT:
        return read_varint(data, offset)
    if wire_type == FIXED64:
        return _read_fixed(data, offset, 8)
    if wire_type == LENGTH_DELIMITED:
        length, offset = read_varint(data, offset)
        return _read_fixed(data, offset, length)
    if wire_type == FIXED32:
        return _read_fixed(data, offset, 4)
    raise WireFormatError(f"Unsupported wire type {wire_type}")


def _read_fixed(data: bytes, offset: int, size: int) -> tuple[bytes, int]:
    end = offset + size
    if end > len(data):
        raise WireFormatError("Truncated field")
    return data[offset:end], end
