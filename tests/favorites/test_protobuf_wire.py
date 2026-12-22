import pytest

from gifhoard.favorites.protobuf_wire import Field, WireFormatError, iter_fields, read_varint


def test_reads_multi_byte_varint():
    assert read_varint(bytes([0xAC, 0x02]), 0) == (300, 2)


def test_iterates_varint_and_length_delimited_fields():
    data = bytes([0x08, 0x96, 0x01, 0x12, 0x03]) + b"abc"
    assert list(iter_fields(data)) == [Field(1, 0, 150), Field(2, 2, b"abc")]


def test_rejects_truncated_payload():
    with pytest.raises(WireFormatError):
        list(iter_fields(bytes([0x12, 0x05]) + b"ab"))
