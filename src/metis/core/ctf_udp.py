"""Wire formats for the UDP services contests put behind their VPN: CoAP and SNMP.

Pure encoders and decoders, no I/O. ``ctf_remote`` sends the datagrams to a granted
endpoint and keeps the transcript. Everything parsed here comes from an untrusted
service, so decoders are bounded and raise ``ValueError`` on malformed input.

- CoAP (RFC 7252): requests with Uri-Path/Uri-Query/Content-Format/Block2 options,
  responses with options and payload, and CoRE link-format (RFC 6690) for
  ``/.well-known/core``.
- SNMP v1/v2c (RFC 1157, RFC 3416) with BER: Get, GetNext and GetBulk requests and
  their responses, including the v2c exception values.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# --------------------------------------------------------------------------- CoAP
COAP_TYPES = {"CON": 0, "NON": 1, "ACK": 2, "RST": 3}
COAP_TYPE_NAMES = {value: name for name, value in COAP_TYPES.items()}
COAP_METHODS = {"get": 1, "post": 2, "put": 3, "delete": 4, "fetch": 5, "patch": 6, "ipatch": 7}
OPTION_NAMES = {1: "If-Match", 3: "Uri-Host", 4: "ETag", 5: "If-None-Match", 6: "Observe", 7: "Uri-Port",
                8: "Location-Path", 11: "Uri-Path", 12: "Content-Format", 14: "Max-Age", 15: "Uri-Query",
                17: "Accept", 20: "Location-Query", 23: "Block2", 27: "Block1", 28: "Size2",
                35: "Proxy-Uri", 39: "Proxy-Scheme", 60: "Size1"}
UINT_OPTIONS = {6, 7, 12, 14, 17, 23, 27, 28, 60}
TEXT_OPTIONS = {3, 8, 11, 15, 20, 35, 39}
CONTENT_FORMATS = {0: "text/plain", 40: "application/link-format", 41: "application/xml",
                   42: "application/octet-stream", 47: "application/exi", 50: "application/json",
                   60: "application/cbor"}
MAX_OPTIONS = 64


def _uint(value: int) -> bytes:
    return b"" if value == 0 else value.to_bytes((value.bit_length() + 7) // 8, "big")


def _option_header(delta: int, length: int) -> tuple[int, bytes, int, bytes]:
    def nibble(value: int) -> tuple[int, bytes]:
        if value < 13:
            return value, b""
        if value < 269:
            return 13, bytes([value - 13])
        return 14, (value - 269).to_bytes(2, "big")
    d, dext = nibble(delta)
    n, lext = nibble(length)
    return d, dext, n, lext


def coap_request(method: str, path: str = "/", *, message_id: int, token: bytes, query: list[str] | None = None,
                 payload: bytes = b"", confirmable: bool = True, content_format: int | None = None,
                 block2: int | None = None, uri_host: str | None = None) -> bytes:
    """Encode a CoAP request. ``block2`` is the raw Block2 option value (num << 4 | szx)."""
    code = COAP_METHODS.get(method.lower())
    if code is None:
        raise ValueError(f"unsupported CoAP method {method!r}")
    if not 0 <= len(token) <= 8:
        raise ValueError("CoAP token must be 0-8 bytes")
    options: list[tuple[int, bytes]] = []
    if uri_host:
        options.append((3, uri_host.encode()))
    # Only the leading separator is syntax: "/a//b/" is Uri-Path "a", "", "b", "" (RFC 7252 6.4),
    # and "/" or "" is the root with no Uri-Path option.
    relative = path.removeprefix("/")
    for segment in relative.split("/") if relative else []:
        options.append((11, segment.encode()))
    if content_format is not None:
        options.append((12, _uint(content_format)))
    for item in query or []:
        options.append((15, item.encode()))
    if block2 is not None:
        options.append((23, _uint(block2)))
    message = bytearray([0x40 | ((0 if confirmable else 1) << 4) | len(token), code])
    message += (message_id & 0xFFFF).to_bytes(2, "big") + token
    previous = 0
    for number, value in sorted(options, key=lambda item: item[0]):
        d, dext, n, lext = _option_header(number - previous, len(value))
        message += bytes([(d << 4) | n]) + dext + lext + value
        previous = number
    if payload:
        message += b"\xff" + payload
    return bytes(message)


def coap_ack(message_id: int) -> bytes:
    """Empty ACK for a confirmable (separate) response."""
    return bytes([0x60, 0x00]) + (message_id & 0xFFFF).to_bytes(2, "big")


@dataclass
class CoapMessage:
    type: str
    code: str
    message_id: int
    token: bytes
    options: list[tuple[int, bytes]] = field(default_factory=list)
    payload: bytes = b""

    def option(self, number: int) -> list[bytes]:
        return [value for key, value in self.options if key == number]

    def describe(self) -> dict[str, Any]:
        described: list[dict[str, Any]] = []
        for number, value in self.options:
            item: dict[str, Any] = {"number": number, "name": OPTION_NAMES.get(number, f"option-{number}")}
            if number in UINT_OPTIONS:
                item["value"] = int.from_bytes(value, "big") if value else 0
                if number == 12:
                    item["format"] = CONTENT_FORMATS.get(item["value"])
                if number in {23, 27}:
                    item["block"] = describe_block(item["value"])
            elif number in TEXT_OPTIONS:
                item["value"] = value.decode("utf-8", "replace")
            else:
                item["hex"] = value.hex()
            described.append(item)
        return {"type": self.type, "code": self.code, "message_id": self.message_id,
                "token": self.token.hex(), "options": described}


def describe_block(value: int) -> dict[str, int | bool]:
    return {"num": value >> 4, "more": bool(value & 0x08), "size": 2 ** ((value & 0x07) + 4)}


def coap_parse(data: bytes) -> CoapMessage:
    if len(data) < 4:
        raise ValueError("CoAP message shorter than its header")
    if data[0] >> 6 != 1:
        raise ValueError("not a CoAP version 1 message")
    kind = COAP_TYPE_NAMES[(data[0] >> 4) & 0x03]
    tkl = data[0] & 0x0F
    if tkl > 8 or len(data) < 4 + tkl:
        raise ValueError("invalid CoAP token length")
    code = f"{data[1] >> 5}.{data[1] & 0x1F:02d}"
    message = CoapMessage(kind, code, int.from_bytes(data[2:4], "big"), data[4:4 + tkl])
    position, number = 4 + tkl, 0
    while position < len(data):
        if data[position] == 0xFF:
            message.payload = data[position + 1:]
            if not message.payload:
                raise ValueError("CoAP payload marker without payload")
            break
        if len(message.options) >= MAX_OPTIONS:
            raise ValueError("too many CoAP options")
        header = data[position]
        position += 1
        values = []
        for nibble in (header >> 4, header & 0x0F):
            if nibble == 15:
                raise ValueError("reserved CoAP option nibble")
            if nibble == 13:
                if position >= len(data):
                    raise ValueError("truncated CoAP option")
                values.append(data[position] + 13)
                position += 1
            elif nibble == 14:
                if position + 2 > len(data):
                    raise ValueError("truncated CoAP option")
                values.append(int.from_bytes(data[position:position + 2], "big") + 269)
                position += 2
            else:
                values.append(nibble)
        number += values[0]
        if position + values[1] > len(data):
            raise ValueError("truncated CoAP option value")
        message.options.append((number, data[position:position + values[1]]))
        position += values[1]
    return message


MAX_LINK_TEXT = 262_144


def parse_link_format(text: str, limit: int = 512) -> list[dict[str, Any]]:
    """CoRE link-format: ``</path>;rt="x";ct=0,...`` -> [{"href": "/path", "rt": "x", "ct": "0"}].

    A single left-to-right scan (linear time on hostile input) that honours quoted values, so
    ``title="a,b;c"`` stays one attribute. Input beyond ``MAX_LINK_TEXT`` characters is ignored.
    """
    text = text[:MAX_LINK_TEXT]
    links: list[dict[str, Any]] = []
    position, size = 0, len(text)
    while position < size and len(links) < limit:
        opening = text.find("<", position)
        if opening < 0:
            break
        closing = text.find(">", opening + 1)
        if closing < 0:
            break
        item: dict[str, Any] = {"href": text[opening + 1:closing]}
        position = closing + 1
        while position < size and text[position] in " \t\r\n":
            position += 1
        while position < size and text[position] == ";":
            position += 1
            start = position
            while position < size and text[position] not in "=;,":
                position += 1
            name = text[start:position].strip()
            value: str | bool = True
            if position < size and text[position] == "=":
                position += 1
                if position < size and text[position] == '"':
                    end = text.find('"', position + 1)
                    end = size if end < 0 else end
                    value = text[position + 1:end]
                    position = min(size, end + 1)
                else:
                    start = position
                    while position < size and text[position] not in ";,":
                        position += 1
                    value = text[start:position].strip()
            if name:
                item[name] = value
            while position < size and text[position] in " \t\r\n":
                position += 1
        links.append(item)
    return links


# --------------------------------------------------------------------------- SNMP
SNMP_VERSIONS = {"1": 0, "2c": 1}
PDU_GET, PDU_GETNEXT, PDU_RESPONSE, PDU_SET, PDU_GETBULK = 0xA0, 0xA1, 0xA2, 0xA3, 0xA5
ERROR_STATUS = {0: "noError", 1: "tooBig", 2: "noSuchName", 3: "badValue", 4: "readOnly", 5: "genErr",
                6: "noAccess", 7: "wrongType", 8: "wrongLength", 9: "wrongEncoding", 10: "wrongValue",
                11: "noCreation", 12: "inconsistentValue", 13: "resourceUnavailable", 14: "commitFailed",
                15: "undoFailed", 16: "authorizationError", 17: "notWritable", 18: "inconsistentName"}
EXCEPTIONS = {0x80: "noSuchObject", 0x81: "noSuchInstance", 0x82: "endOfMibView"}
MAX_DEPTH = 16
MAX_VARBINDS = 256


def _ber_length(length: int) -> bytes:
    if length < 0x80:
        return bytes([length])
    raw = length.to_bytes((length.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _tlv(tag: int, value: bytes) -> bytes:
    return bytes([tag]) + _ber_length(len(value)) + value


def _ber_int(value: int) -> bytes:
    length = max(1, (value.bit_length() + 8) // 8)
    return _tlv(0x02, value.to_bytes(length, "big", signed=True))


def parse_oid(text: str) -> tuple[int, ...]:
    parts = tuple(int(part) for part in text.strip().lstrip(".").split(".") if part != "")
    if len(parts) < 2 or parts[0] > 2 or (parts[0] < 2 and parts[1] > 39) or any(part < 0 for part in parts):
        raise ValueError(f"invalid OID {text!r}")
    return parts


def format_oid(oid: tuple[int, ...]) -> str:
    return ".".join(str(part) for part in oid)


def _ber_oid(oid: tuple[int, ...]) -> bytes:
    body = bytearray()
    for part in (oid[0] * 40 + oid[1], *oid[2:]):
        chunk = [part & 0x7F]
        part >>= 7
        while part:
            chunk.append(0x80 | (part & 0x7F))
            part >>= 7
        body += bytes(reversed(chunk))
    return _tlv(0x06, bytes(body))


def snmp_request(pdu: int, oids: list[tuple[int, ...]], *, community: str, version: str, request_id: int,
                 max_repetitions: int = 10) -> bytes:
    if version not in SNMP_VERSIONS:
        raise ValueError("SNMP version must be 1 or 2c")
    if pdu == PDU_GETBULK and version == "1":
        raise ValueError("GetBulk needs SNMP v2c")
    varbinds = b"".join(_tlv(0x30, _ber_oid(oid) + b"\x05\x00") for oid in oids)
    second, third = (0, max_repetitions) if pdu == PDU_GETBULK else (0, 0)
    body = _ber_int(request_id) + _ber_int(second) + _ber_int(third) + _tlv(0x30, varbinds)
    message = _ber_int(SNMP_VERSIONS[version]) + _tlv(0x04, community.encode()) + _tlv(pdu, body)
    return _tlv(0x30, message)


def _read_tlv(data: bytes, position: int) -> tuple[int, bytes, int]:
    if position + 2 > len(data):
        raise ValueError("truncated BER element")
    tag, first = data[position], data[position + 1]
    position += 2
    if first & 0x80:
        count = first & 0x7F
        if count == 0 or count > 4 or position + count > len(data):
            raise ValueError("unsupported BER length")
        length = int.from_bytes(data[position:position + count], "big")
        position += count
    else:
        length = first
    if position + length > len(data):
        raise ValueError("truncated BER value")
    return tag, data[position:position + length], position + length


def _children(data: bytes) -> list[tuple[int, bytes]]:
    items, position = [], 0
    while position < len(data):
        tag, value, position = _read_tlv(data, position)
        items.append((tag, value))
        if len(items) > MAX_VARBINDS * 2:
            raise ValueError("too many BER elements")
    return items


def _decode_oid(value: bytes) -> tuple[int, ...]:
    if not value or value[-1] & 0x80:
        raise ValueError("empty or truncated OID")
    numbers, current = [], 0
    for byte in value:
        current = (current << 7) | (byte & 0x7F)
        if not byte & 0x80:
            numbers.append(current)
            current = 0
    first = min(numbers[0] // 40, 2)
    return (first, numbers[0] - 40 * first, *numbers[1:])


def _decode_value(tag: int, value: bytes) -> dict[str, Any]:
    if tag == 0x02:
        return {"type": "INTEGER", "value": int.from_bytes(value, "big", signed=True)}
    if tag == 0x04:
        try:
            text = value.decode("utf-8")
            printable = all(char.isprintable() or char in "\r\n\t" for char in text)
        except UnicodeDecodeError:
            printable = False
        return {"type": "OCTET STRING", "value": text if printable else None, "hex": value.hex()}
    if tag == 0x05:
        return {"type": "NULL", "value": None}
    if tag == 0x06:
        return {"type": "OID", "value": format_oid(_decode_oid(value))}
    if tag == 0x40 and len(value) == 4:
        return {"type": "IpAddress", "value": ".".join(str(byte) for byte in value)}
    if tag in {0x41, 0x42, 0x43, 0x46, 0x47}:
        name = {0x41: "Counter32", 0x42: "Gauge32", 0x43: "TimeTicks", 0x46: "Counter64", 0x47: "UInteger32"}[tag]
        return {"type": name, "value": int.from_bytes(value, "big")}
    if tag == 0x44:
        return {"type": "Opaque", "hex": value.hex()}
    if tag in EXCEPTIONS:
        return {"type": EXCEPTIONS[tag], "value": None, "exception": True}
    return {"type": f"tag-0x{tag:02x}", "hex": value.hex()}


def snmp_parse(data: bytes) -> dict[str, Any]:
    tag, message, _ = _read_tlv(data, 0)
    if tag != 0x30:
        raise ValueError("SNMP message is not a SEQUENCE")
    parts = _children(message)
    if len(parts) < 3 or parts[0][0] != 0x02 or parts[1][0] != 0x04:
        raise ValueError("malformed SNMP message")
    version = {0: "1", 1: "2c", 3: "3"}.get(int.from_bytes(parts[0][1], "big"), "unknown")
    pdu_tag, pdu = parts[2]
    fields = _children(pdu)
    if len(fields) != 4 or fields[3][0] != 0x30:
        raise ValueError("malformed SNMP PDU")
    status = int.from_bytes(fields[1][1], "big", signed=True)
    varbinds = []
    for item_tag, item in _children(fields[3][1])[:MAX_VARBINDS]:
        pair = _children(item)
        if item_tag != 0x30 or len(pair) != 2 or pair[0][0] != 0x06:
            raise ValueError("malformed SNMP varbind")
        varbinds.append({"oid": format_oid(_decode_oid(pair[0][1])), **_decode_value(*pair[1])})
    return {"version": version, "community": parts[1][1].decode("utf-8", "replace"), "pdu": f"0x{pdu_tag:02x}",
            "request_id": int.from_bytes(fields[0][1], "big", signed=True),
            "error_status": ERROR_STATUS.get(status, str(status)),
            "error_index": int.from_bytes(fields[2][1], "big", signed=True), "varbinds": varbinds}


def oid_in_subtree(oid: str, root: tuple[int, ...]) -> bool:
    parts = parse_oid(oid)
    return parts[:len(root)] == root and len(parts) > len(root)
