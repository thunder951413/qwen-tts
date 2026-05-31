#!/usr/bin/env python3
"""Local HTTP API for Qwen3 TTS Instruct Flash."""

from __future__ import annotations

import base64
import json
import os
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse


DEFAULT_MODEL = "qwen3-tts-instruct-flash"
SERVICE_VERSION = "2026.05.31-segmented-tts-v2"
DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/api/v1"
INTL_BASE_URL = "https://dashscope-intl.aliyuncs.com/api/v1"
GENERATION_PATH = "/services/aigc/multimodal-generation/generation"

LANGUAGE_TYPES = [
    "Auto",
    "Chinese",
    "English",
    "German",
    "Italian",
    "Portuguese",
    "Spanish",
    "Japanese",
    "Korean",
    "French",
    "Russian",
]

SYSTEM_VOICES = [
    "Cherry",
    "Serena",
    "Ethan",
    "Chelsie",
    "Momo",
    "Vivian",
    "Moon",
    "Maia",
    "Kai",
    "Nofish",
    "Bella",
    "Jennifer",
    "Ryan",
    "Katerina",
    "Aiden",
    "Eldric Sage",
    "Mia",
    "Mochi",
    "Bellona",
    "Vincent",
    "Bunny",
    "Neil",
    "Elias",
    "Arthur",
    "Nini",
    "Seren",
    "Pip",
    "Stella",
    "Bodega",
    "Sonrisa",
    "Alek",
    "Dolce",
    "Sohee",
    "Ono Anna",
    "Lenn",
    "Emilien",
    "Andre",
    "Radio Gol",
    "Dylan",
    "Jada",
    "Li",
    "Marcus",
    "Roy",
    "Peter",
    "Sunny",
    "Eric",
    "Rocky",
    "Kiki",
]

DEFAULT_UNIT_PRICE_CNY_PER_10K = 0.8
DEFAULT_MAX_SEGMENT_CHARS = 600


class ApiError(Exception):
    def __init__(self, status: int, message: str, details: Any | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details


@dataclass
class TtsRequest:
    text: str
    voice: str
    model: str = DEFAULT_MODEL
    language_type: str = "Auto"
    instructions: str | None = None
    optimize_instructions: bool = False
    stream: bool = False
    download: bool = False
    audio_format: str = "url"
    max_segment_chars: int = DEFAULT_MAX_SEGMENT_CHARS
    extra_input: dict[str, Any] | None = None
    extra_payload: dict[str, Any] | None = None

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "TtsRequest":
        text = data.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ApiError(HTTPStatus.BAD_REQUEST, "`text` must be a non-empty string.")

        voice = data.get("voice", "Cherry")
        if not isinstance(voice, str) or not voice.strip():
            raise ApiError(HTTPStatus.BAD_REQUEST, "`voice` must be a non-empty string.")

        language_type = data.get("language_type", "Auto")
        if not isinstance(language_type, str) or not language_type.strip():
            raise ApiError(HTTPStatus.BAD_REQUEST, "`language_type` must be a string.")

        instructions = data.get("instructions")
        if instructions is not None and not isinstance(instructions, str):
            raise ApiError(HTTPStatus.BAD_REQUEST, "`instructions` must be a string.")

        return cls(
            text=text,
            voice=voice,
            model=str(data.get("model") or DEFAULT_MODEL),
            language_type=language_type,
            instructions=instructions,
            optimize_instructions=bool(data.get("optimize_instructions", False)),
            stream=bool(data.get("stream", False)),
            download=bool(data.get("download", False)),
            audio_format=str(data.get("audio_format") or "url"),
            max_segment_chars=validated_segment_limit(data.get("max_segment_chars")),
            extra_input=as_object(data.get("extra_input"), "extra_input"),
            extra_payload=as_object(data.get("extra_payload"), "extra_payload"),
        )

    def to_dashscope_payload(self) -> dict[str, Any]:
        input_data: dict[str, Any] = {
            "text": self.text,
            "voice": self.voice,
            "language_type": self.language_type,
        }
        if self.instructions:
            input_data["instructions"] = self.instructions
            input_data["optimize_instructions"] = self.optimize_instructions
        if self.extra_input:
            input_data.update(self.extra_input)

        payload: dict[str, Any] = {
            "model": self.model,
            "input": input_data,
        }
        if self.extra_payload:
            payload.update(self.extra_payload)
        return payload


def as_object(value: Any, name: str) -> dict[str, Any] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ApiError(HTTPStatus.BAD_REQUEST, f"`{name}` must be an object.")
    return value


def validated_segment_limit(value: Any) -> int:
    if value is None or value == "":
        return DEFAULT_MAX_SEGMENT_CHARS
    try:
        limit = int(value)
    except (TypeError, ValueError) as exc:
        raise ApiError(HTTPStatus.BAD_REQUEST, "`max_segment_chars` must be a number.") from exc
    if limit < 1 or limit > DEFAULT_MAX_SEGMENT_CHARS:
        raise ApiError(HTTPStatus.BAD_REQUEST, f"`max_segment_chars` must be between 1 and {DEFAULT_MAX_SEGMENT_CHARS}.")
    return limit


def get_api_key(handler: BaseHTTPRequestHandler, data: dict[str, Any]) -> str:
    auth = handler.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()

    header_key = handler.headers.get("X-DashScope-API-Key")
    if header_key:
        return header_key.strip()

    body_key = data.get("api_key")
    if isinstance(body_key, str) and body_key.strip():
        return body_key.strip()

    env_key = os.getenv("DASHSCOPE_API_KEY", "")
    if env_key:
        return env_key.strip()

    raise ApiError(
        HTTPStatus.UNAUTHORIZED,
        "Missing DashScope API key. Set DASHSCOPE_API_KEY or pass Authorization: Bearer <key>.",
    )


def get_base_url(data: dict[str, Any]) -> str:
    if isinstance(data.get("base_url"), str) and data["base_url"].strip():
        return data["base_url"].strip().rstrip("/")

    region = str(data.get("region") or os.getenv("DASHSCOPE_REGION") or "cn").lower()
    if region in {"intl", "international", "sg", "singapore"}:
        return INTL_BASE_URL

    env_base = os.getenv("DASHSCOPE_BASE_URL", "")
    return (env_base or DEFAULT_BASE_URL).rstrip("/")


def post_json(url: str, api_key: str, payload: dict[str, Any], stream: bool) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if stream:
        headers["X-DashScope-SSE"] = "enable"

    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=float(os.getenv("DASHSCOPE_TIMEOUT", "120"))) as response:
            raw = response.read().decode("utf-8")
            if stream:
                return parse_sse(raw)
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise ApiError(exc.code, "DashScope request failed.", parse_possible_json(raw)) from exc
    except urllib.error.URLError as exc:
        raise ApiError(HTTPStatus.BAD_GATEWAY, f"Cannot reach DashScope: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise ApiError(HTTPStatus.BAD_GATEWAY, "DashScope returned invalid JSON.") from exc


def parse_possible_json(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def parse_sse(raw: str) -> dict[str, Any]:
    events: list[Any] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        value = line[5:].strip()
        if not value or value == "[DONE]":
            continue
        events.append(parse_possible_json(value))

    last = events[-1] if events else None
    return {"events": events, "last": last}


def dashscope_error_from_result(result: dict[str, Any]) -> dict[str, Any] | None:
    candidates: list[Any] = [result.get("last"), result]
    events = result.get("events")
    if isinstance(events, list):
        candidates.extend(events)

    for item in candidates:
        if not isinstance(item, dict):
            continue
        code = item.get("code")
        message = item.get("message")
        if code or message:
            return {
                "request_id": item.get("request_id") or result.get("request_id"),
                "code": code,
                "message": message,
            }
    return None


def audio_url_from_result(result: dict[str, Any]) -> str | None:
    output = result.get("output")
    if not isinstance(output, dict):
        return None
    audio = output.get("audio")
    if not isinstance(audio, dict):
        return None
    url = audio.get("url")
    return url if isinstance(url, str) and url else None


def audio_data_items_from_result(result: dict[str, Any]) -> list[str]:
    items: list[str] = []

    def add_from_event(event: Any) -> None:
        if not isinstance(event, dict):
            return
        output = event.get("output")
        if not isinstance(output, dict):
            return
        audio = output.get("audio")
        if not isinstance(audio, dict):
            return
        data = audio.get("data")
        if isinstance(data, str) and data:
            items.append(data)

    add_from_event(result)
    events = result.get("events")
    if isinstance(events, list):
        for event in events:
            add_from_event(event)
    return items


def decode_audio_data(value: str) -> tuple[bytes, str | None]:
    content_type = None
    raw = value.strip()
    if raw.startswith("data:") and "," in raw:
        header, raw = raw.split(",", 1)
        content_type = header[5:].split(";", 1)[0] or None
    return base64.b64decode(raw), content_type


def has_audio_container(data: bytes) -> bool:
    return (
        data.startswith(b"RIFF")
        or data.startswith(b"ID3")
        or data.startswith(b"\xff\xfb")
        or data.startswith(b"\xff\xf3")
        or data.startswith(b"\xff\xf2")
        or data.startswith(b"OggS")
        or data[4:8] == b"ftyp"
    )


def wav_wrap_pcm(data: bytes, sample_rate: int = 24000, channels: int = 1, bits_per_sample: int = 16) -> bytes:
    byte_rate = sample_rate * channels * bits_per_sample // 8
    block_align = channels * bits_per_sample // 8
    header = b"".join(
        [
            b"RIFF",
            (36 + len(data)).to_bytes(4, "little"),
            b"WAVEfmt ",
            (16).to_bytes(4, "little"),
            (1).to_bytes(2, "little"),
            channels.to_bytes(2, "little"),
            sample_rate.to_bytes(4, "little"),
            byte_rate.to_bytes(4, "little"),
            block_align.to_bytes(2, "little"),
            bits_per_sample.to_bytes(2, "little"),
            b"data",
            len(data).to_bytes(4, "little"),
        ]
    )
    return header + data


def wav_payload(data: bytes) -> tuple[bytes, tuple[int, int, int] | None]:
    if not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
        return data, None

    offset = 12
    sample_rate = 24000
    channels = 1
    bits_per_sample = 16
    payload = b""
    while offset + 8 <= len(data):
        chunk_id = data[offset : offset + 4]
        chunk_size = int.from_bytes(data[offset + 4 : offset + 8], "little")
        chunk_start = offset + 8
        chunk_end = chunk_start + chunk_size
        chunk = data[chunk_start:chunk_end]
        if chunk_id == b"fmt " and len(chunk) >= 16:
            channels = int.from_bytes(chunk[2:4], "little")
            sample_rate = int.from_bytes(chunk[4:8], "little")
            bits_per_sample = int.from_bytes(chunk[14:16], "little")
        elif chunk_id == b"data":
            payload += chunk
        offset = chunk_end + (chunk_size % 2)

    if not payload:
        return data, None
    return payload, (sample_rate, channels, bits_per_sample)


def combine_audio_parts(parts: list[tuple[bytes, str, str]], request_body: dict[str, Any]) -> tuple[bytes, str, str]:
    if not parts:
        raise ApiError(HTTPStatus.BAD_GATEWAY, "No audio parts were generated.")
    if len(parts) == 1:
        return parts[0]

    if all(content_type == "audio/wav" or audio.startswith(b"RIFF") for audio, content_type, _ in parts):
        payloads: list[bytes] = []
        fmt: tuple[int, int, int] | None = None
        for audio, _, _ in parts:
            payload, part_fmt = wav_payload(audio)
            payloads.append(payload)
            if part_fmt:
                fmt = fmt or part_fmt
        sample_rate, channels, bits_per_sample = fmt or (
            int(request_body.get("sample_rate") or request_body.get("audio_sample_rate") or 24000),
            int(request_body.get("channels") or request_body.get("audio_channels") or 1),
            16,
        )
        return wav_wrap_pcm(b"".join(payloads), sample_rate, channels, bits_per_sample), "audio/wav", "merged-wav"

    first_type = parts[0][1]
    if all(content_type == first_type for _, content_type, _ in parts):
        return b"".join(audio for audio, _, _ in parts), first_type, "merged-binary"

    raise ApiError(
        HTTPStatus.BAD_GATEWAY,
        "Generated audio parts use mixed formats and cannot be merged safely.",
        {"content_types": [content_type for _, content_type, _ in parts]},
    )


def audio_bytes_from_result(result: dict[str, Any], request_body: dict[str, Any]) -> tuple[bytes, str, str] | None:
    url = audio_url_from_result(result)
    if url:
        audio, content_type = fetch_audio(url)
        return audio, content_type, "url"

    chunks: list[bytes] = []
    content_type = None
    for item in audio_data_items_from_result(result):
        chunk, item_content_type = decode_audio_data(item)
        if chunk:
            chunks.append(chunk)
        if item_content_type:
            content_type = item_content_type

    if not chunks:
        return None

    audio = b"".join(chunks)
    if content_type:
        return audio, content_type, "data"
    if has_audio_container(audio):
        return audio, "audio/wav" if audio.startswith(b"RIFF") else "application/octet-stream", "data"

    sample_rate = int(request_body.get("sample_rate") or request_body.get("audio_sample_rate") or 24000)
    channels = int(request_body.get("channels") or request_body.get("audio_channels") or 1)
    return wav_wrap_pcm(audio, sample_rate=sample_rate, channels=channels), "audio/wav", "pcm-data"


def fetch_audio(url: str) -> tuple[bytes, str]:
    try:
        with urllib.request.urlopen(url, timeout=float(os.getenv("AUDIO_DOWNLOAD_TIMEOUT", "120"))) as response:
            content_type = response.headers.get("Content-Type", "audio/wav")
            return response.read(), content_type
    except urllib.error.URLError as exc:
        raise ApiError(HTTPStatus.BAD_GATEWAY, f"Cannot download generated audio: {exc.reason}") from exc


def billed_character_count(text: str) -> int:
    total = 0
    for char in text:
        code = ord(char)
        if (
            0x3400 <= code <= 0x4DBF
            or 0x4E00 <= code <= 0x9FFF
            or 0xF900 <= code <= 0xFAFF
            or 0x20000 <= code <= 0x2A6DF
            or 0x2A700 <= code <= 0x2B73F
            or 0x2B740 <= code <= 0x2B81F
            or 0x2B820 <= code <= 0x2CEAF
            or 0x2CEB0 <= code <= 0x2EBEF
            or 0x30000 <= code <= 0x3134F
        ):
            total += 2
        else:
            total += 1
    return total


def split_text_by_billed_chars(text: str, limit: int = DEFAULT_MAX_SEGMENT_CHARS) -> list[str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []

    segments: list[str] = []
    current = ""
    current_count = 0
    last_break_index = -1
    break_chars = set("。！？!?；;，,\n、：:）)】]》>」』”\"' ")

    for char in normalized:
        char_count = billed_character_count(char)
        if current and current_count + char_count > limit:
            if last_break_index >= 0:
                head = current[: last_break_index + 1].strip()
                tail = current[last_break_index + 1 :].lstrip()
                if head:
                    segments.append(head)
                current = tail
                current_count = billed_character_count(current)
            else:
                segments.append(current.strip())
                current = ""
                current_count = 0

            last_break_index = -1
            for idx, existing in enumerate(current):
                if existing in break_chars:
                    last_break_index = idx

        current += char
        current_count += char_count
        if char in break_chars:
            last_break_index = len(current) - 1

    if current.strip():
        segments.append(current.strip())
    return segments


def usage_estimate(request_data: TtsRequest, data: dict[str, Any]) -> dict[str, Any]:
    unit_price = data.get("unit_price_cny_per_10k")
    try:
        unit_price_cny = float(unit_price) if unit_price is not None else DEFAULT_UNIT_PRICE_CNY_PER_10K
    except (TypeError, ValueError):
        unit_price_cny = DEFAULT_UNIT_PRICE_CNY_PER_10K

    billed_chars = billed_character_count(request_data.text)
    return {
        "model": request_data.model,
        "text_length": len(request_data.text),
        "billed_characters": billed_chars,
        "unit_price_cny_per_10k_characters": unit_price_cny,
        "estimated_cost_cny": round(billed_chars / 10000 * unit_price_cny, 8),
        "estimated_segments": len(split_text_by_billed_chars(request_data.text, request_data.max_segment_chars)),
        "billing_rule": "按输入文本字符数计费，输出不计费；汉字按 2 个字符计，其他字符按 1 个字符计。",
        "free_quota_note": "中国内地部署范围通常有 1 万字符免费额度，有效期以阿里云百炼账号开通时间为准。",
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "QwenTtsLocal/1.0"

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/health":
            self.write_json({"ok": True, "time": int(time.time()), "version": SERVICE_VERSION})
            return
        if path == "/v1/voices":
            self.write_json({"voices": SYSTEM_VOICES, "language_types": LANGUAGE_TYPES})
            return
        if path in {"/", "/docs"}:
            self.write_json(api_docs())
            return
        self.write_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        try:
            path = urlparse(self.path).path
            if path == "/admin/shutdown":
                self.write_json({"ok": True, "message": "Shutting down."})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return

            data = self.read_json()

            if path == "/v1/tts":
                self.handle_tts(data, return_audio=False)
                return
            if path == "/v1/tts/audio":
                self.handle_tts(data, return_audio=True)
                return

            self.write_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
        except ApiError as exc:
            self.write_json({"error": exc.message, "details": exc.details}, exc.status)
        except Exception as exc:
            traceback.print_exc()
            self.write_json({"error": "Internal server error.", "details": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def handle_tts(self, data: dict[str, Any], return_audio: bool) -> None:
        api_key = get_api_key(self, data)
        request_data = TtsRequest.from_json(data)
        base_url = get_base_url(data)
        segments = split_text_by_billed_chars(request_data.text, request_data.max_segment_chars)
        if not segments:
            raise ApiError(HTTPStatus.BAD_REQUEST, "`text` must be a non-empty string.")

        segment_results: list[dict[str, Any]] = []
        audio_parts: list[tuple[bytes, str, str]] = []
        needs_audio = return_audio or request_data.download or request_data.audio_format == "base64"

        for index, segment_text in enumerate(segments, start=1):
            segment_request = TtsRequest(
                text=segment_text,
                voice=request_data.voice,
                model=request_data.model,
                language_type=request_data.language_type,
                instructions=request_data.instructions,
                optimize_instructions=request_data.optimize_instructions,
                stream=request_data.stream,
                download=request_data.download,
                audio_format=request_data.audio_format,
                max_segment_chars=request_data.max_segment_chars,
                extra_input=request_data.extra_input,
                extra_payload=request_data.extra_payload,
            )
            segment_result = post_json(
                f"{base_url}{GENERATION_PATH}",
                api_key,
                segment_request.to_dashscope_payload(),
                stream=segment_request.stream,
            )
            dashscope_error = dashscope_error_from_result(segment_result)
            if dashscope_error:
                dashscope_error["segment"] = index
                dashscope_error["segment_billed_characters"] = billed_character_count(segment_text)
                raise ApiError(HTTPStatus.BAD_GATEWAY, "DashScope request failed.", dashscope_error)
            segment_result["local_usage_estimate"] = usage_estimate(segment_request, data)
            segment_results.append(
                {
                    "index": index,
                    "text": segment_text,
                    "billed_characters": billed_character_count(segment_text),
                    "result": segment_result,
                }
            )

            if needs_audio:
                audio_result = audio_bytes_from_result(segment_result, data)
                if not audio_result:
                    raise ApiError(
                        HTTPStatus.BAD_GATEWAY,
                        "DashScope response did not include audio URL or audio data.",
                        {"segment": index, "result": segment_result},
                    )
                audio_parts.append(audio_result)

        result = segment_results[0]["result"] if len(segment_results) == 1 else {
            "output": {
                "segments": [
                    {
                        "index": item["index"],
                        "text": item["text"],
                        "billed_characters": item["billed_characters"],
                        "request_id": item["result"].get("request_id"),
                        "audio": item["result"].get("output", {}).get("audio")
                        if isinstance(item["result"].get("output"), dict)
                        else None,
                    }
                    for item in segment_results
                ]
            },
            "segment_results": segment_results,
        }
        result["local_usage_estimate"] = usage_estimate(request_data, data)
        result["local_segmentation"] = {
            "enabled": len(segment_results) > 1,
            "max_segment_chars": request_data.max_segment_chars,
            "segment_count": len(segment_results),
            "segments": [
                {
                    "index": item["index"],
                    "text_length": len(item["text"]),
                    "billed_characters": item["billed_characters"],
                }
                for item in segment_results
            ],
        }

        if needs_audio:
            audio, content_type, source = combine_audio_parts(audio_parts, data)
            if return_audio:
                self.write_bytes(audio, content_type)
                return
            result["audio_base64"] = base64.b64encode(audio).decode("ascii")
            result["audio_content_type"] = content_type
            result["audio_source"] = source

        self.write_json(result)

    def read_json(self) -> dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length).decode("utf-8")
        if not raw:
            return {}
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ApiError(HTTPStatus.BAD_REQUEST, "Request body must be valid JSON.") from exc
        if not isinstance(data, dict):
            raise ApiError(HTTPStatus.BAD_REQUEST, "Request body must be a JSON object.")
        return data

    def write_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def write_bytes(self, data: bytes, content_type: str, status: int = HTTPStatus.OK) -> None:
        self.send_response(int(status))
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type, X-DashScope-API-Key")
        self.end_headers()

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), fmt % args))


def api_docs() -> dict[str, Any]:
    return {
        "name": "Qwen3 TTS Local API",
        "endpoints": {
            "GET /health": "Health check.",
            "GET /v1/voices": "Known voice and language_type values.",
            "POST /v1/tts": "Generate speech and return DashScope JSON. Add download=true or audio_format=base64 to include audio_base64.",
            "POST /v1/tts/audio": "Generate speech and return audio bytes directly.",
        },
        "example": {
            "text": "欢迎使用本地语音合成服务。",
            "voice": "Cherry",
            "language_type": "Chinese",
            "instructions": "语速自然，语气亲切。",
            "optimize_instructions": True,
        },
    }


def main() -> None:
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Qwen3 TTS local API is running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
