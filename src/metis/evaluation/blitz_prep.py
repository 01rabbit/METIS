"""Work the blitz controller does for the solver: up-front triage and a library of past solves.

Triage runs when a task starts, before its solver, within a few seconds. It extracts the
distributed archives into ``files/_extracted``, identifies every file, and summarises what a
solver usually looks at in its first turns (text heads, strings, EXIF, pcap protocol
hierarchy, the challenge web page, the ``nc`` banner). Parsers that read distributed files
(``file``, ``exiftool``, ``tshark``) run under the task's Seatbelt profile.

The library keeps the commands of sessions the scoreboard confirmed, with every flag value
replaced. A new task gets the most similar entries (by shared words of statement and file
types) copied into ``./library`` and listed in its prompt. Entries of the same task are never
offered, so an evaluation on a suite the library was built from stays leave-one-out. Optional
cards (title, technique, tags) are written by a local Ollama model; the model sees only the
already redacted steps.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import socket
import subprocess
import tarfile
import time
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

SANDBOX_EXEC = "/usr/bin/sandbox-exec"
SYSTEM_PATH = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
EXTRACT_LIMIT = 256 * 1024 * 1024
TRIAGE_CHARS = 6000
EMBED_MODEL = "embeddinggemma"
CARD_MODEL = "gemma4:12b"
OLLAMA = "http://127.0.0.1:11434"
# embeddinggemma, statements of the U-25 suite against the 25-entry library (leave-one-out,
# 2026-12-01): median similarity 0.53, 90th percentile 0.61; same-technique pairs score 0.62-0.77
# (13/30 stack overflows 0.76, 02/05 pcap 0.71, 28/09 web 0.71). Below 0.6 an entry is not offered.
EMBED_MINIMUM = 0.6
ARCHIVE = re.compile(r"\.(zip|tar|tgz|tar\.gz|tar\.bz2|tar\.xz|apk|jar|docx|xlsx|pptx|odt)$", re.IGNORECASE)
# NUL and other control characters cannot go into a command-line prompt.
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
FLAGLIKE = re.compile(r"\b[A-Za-z][A-Za-z0-9_]{1,15}\{[^{}\s]{3,200}\}")
REGEX_CHARS = re.compile(r"[\[\]()*+?\\|^$]")
EXIF_KEYS = re.compile(r"^(Comment|UserComment|XPComment|ImageDescription|Description|Title|Subject|Artist|Author|"
                       r"Creator|Copyright|Software|Make|Model|DateTimeOriginal|CreateDate|GPS\w*|Keywords|"
                       r"Caption-Abstract|Warning)\s*:", re.IGNORECASE)


# --- triage -------------------------------------------------------------------------------------


def _safe_members(names: list[str], dest: Path) -> list[tuple[str, Path]]:
    out = []
    for name in names:
        target = (dest / name).resolve()
        if name.endswith("/") or not str(target).startswith(str(dest.resolve()) + "/"):
            continue
        out.append((name, target))
    return out


def extract_archives(files: Path, deadline: float) -> list[str]:
    """Extract archives once (and archives inside them once more); never follow links or escape."""
    notes: list[str] = []
    budget = EXTRACT_LIMIT
    queue = [(p, 0) for p in sorted(files.rglob("*")) if p.is_file() and ARCHIVE.search(p.name)]
    while queue and time.monotonic() < deadline:
        archive, depth = queue.pop(0)
        dest = files / "_extracted" / archive.relative_to(files).as_posix().replace("/", "__")
        try:
            if zipfile.is_zipfile(archive):
                with zipfile.ZipFile(archive) as zf:
                    infos = [i for i in zf.infolist() if not i.is_dir()]
                    if any(i.flag_bits & 1 for i in infos):
                        notes.append(f"{archive.relative_to(files)}: password-protected zip, not extracted")
                        continue
                    for name, target in _safe_members([i.filename for i in infos], dest):
                        info = zf.getinfo(name)
                        if info.file_size > budget:
                            notes.append(f"{archive.relative_to(files)}: stopped, size limit")
                            break
                        budget -= info.file_size
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(zf.read(info))
            elif tarfile.is_tarfile(archive):
                with tarfile.open(archive) as tf:
                    members = {m.name: m for m in tf.getmembers() if m.isfile()}
                    for name, target in _safe_members(list(members), dest):
                        member = members[name]
                        if member.size > budget:
                            notes.append(f"{archive.relative_to(files)}: stopped, size limit")
                            break
                        budget -= member.size
                        handle = tf.extractfile(member)
                        if handle is None:
                            continue
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(handle.read())
            else:
                continue
        except (OSError, zipfile.BadZipFile, tarfile.TarError, RuntimeError, ValueError) as exc:
            notes.append(f"{archive.relative_to(files)}: not extracted ({type(exc).__name__})")
            continue
        notes.append(f"{archive.relative_to(files)} -> files/{dest.relative_to(files)}/")
        if depth == 0 and dest.is_dir():
            queue += [(p, 1) for p in sorted(dest.rglob("*")) if p.is_file() and ARCHIVE.search(p.name)]
    return notes


def _sandboxed(argv: list[str], *, profile: Path, cwd: Path, timeout: float) -> str:
    if timeout <= 0.2 or not shutil.which(argv[0]):
        return ""
    try:
        done = subprocess.run([SANDBOX_EXEC, "-f", str(profile), *argv], check=False, cwd=cwd,
                              capture_output=True,
                              timeout=timeout, env={"PATH": SYSTEM_PATH, "HOME": str(cwd / "tmp"),
                                                    "TMPDIR": str(cwd / "tmp"), "LANG": "C"})
    except (subprocess.TimeoutExpired, OSError):
        return ""
    return done.stdout.decode("utf-8", errors="replace")


def _strings(data: bytes, limit: int = 12) -> list[str]:
    seen: list[str] = []
    for match in re.finditer(rb"[\x20-\x7e]{6,}", data[:4 * 1024 * 1024]):
        text = match.group().decode()[:120]
        if text not in seen:
            seen.append(text)
        if len(seen) >= limit:
            break
    return seen


def _fetch(url: str, proxy_port: int, timeout: float) -> str:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler(
        {"http": f"http://127.0.0.1:{proxy_port}", "https": f"http://127.0.0.1:{proxy_port}"}))
    try:
        with opener.open(url, timeout=timeout) as response:
            body = response.read(200_000).decode("utf-8", errors="replace")
            headers = {k: v for k, v in response.headers.items()
                       if k.lower() in {"server", "set-cookie", "content-type", "x-powered-by", "location"}}
            status = response.status
    except Exception as exc:  # noqa: BLE001 - any failure is just reported to the solver
        return f"GET {url}: {type(exc).__name__}"
    refs = sorted(set(re.findall(r"""(?:src|href|action)=["']([^"'#]{1,120})["']""", body)))[:25]
    return (f"GET {url} -> {status} {json.dumps(headers)}\nreferences: {', '.join(refs) or '-'}\n"
            f"body head:\n{body[:1500]}")


def _banner(host: str, port: int, timeout: float) -> str:
    try:
        with socket.create_connection((host, port), timeout=timeout) as conn:
            conn.settimeout(timeout)
            data = b""
            end = time.monotonic() + timeout
            while time.monotonic() < end and len(data) < 2000:
                try:
                    chunk = conn.recv(2000)
                except TimeoutError:
                    break
                if not chunk:
                    break
                data += chunk
    except OSError as exc:
        return f"nc {host} {port}: {type(exc).__name__}"
    return f"nc {host} {port} banner:\n{data.decode('utf-8', errors='replace')[:800]}"


def triage(work: Path, *, hosts: tuple[str, ...], ports: tuple[int, ...], profile: Path, proxy_port: int,
           budget: float = 4.0) -> str:
    """Summary for the prompt; also written to ``TRIAGE.md``. Bounded by ``budget`` seconds."""
    start = time.monotonic()
    deadline = start + budget
    files = work / "files"
    parts: list[str] = []
    if files.is_dir():
        notes = extract_archives(files, deadline - 1.0)
        if notes:
            parts.append("Archives:\n" + "\n".join(f"- {n}" for n in notes))
        paths = sorted(p for p in files.rglob("*") if p.is_file())[:80]
        kinds = _sandboxed(["file", "-b", "--", *[str(p.relative_to(work)) for p in paths]], profile=profile,
                           cwd=work, timeout=min(2.0, deadline - time.monotonic())).splitlines()
        if len(kinds) != len(paths):
            kinds = ["?"] * len(paths)
        listing = []
        details: list[str] = []
        for path, kind in zip(paths, kinds, strict=True):
            rel = path.relative_to(work)
            listing.append(f"- {rel} ({path.stat().st_size} B): {kind[:110]}")
            if time.monotonic() > deadline - 0.5 or len(details) >= 10:
                continue
            lowered = kind.lower()
            if "pcap" in lowered or path.suffix.lower() in {".pcap", ".pcapng"}:
                out = _sandboxed(["tshark", "-r", str(rel), "-q", "-z", "io,phs", "-z", "conv,tcp"], profile=profile,
                                 cwd=work, timeout=min(2.5, deadline - time.monotonic()))
                lines = [ln for ln in out.splitlines() if ln.strip() and not ln.startswith("=")]
                details.append(f"{rel} (tshark):\n" + "\n".join(lines[:30]))
            elif any(k in lowered for k in ("image data", "jpeg", "png", "gif", "tiff", "webp", "heif")):
                out = _sandboxed(["exiftool", "-S", "-fast2", str(rel)], profile=profile, cwd=work,
                                 timeout=min(1.5, deadline - time.monotonic()))
                lines = [ln for ln in out.splitlines() if EXIF_KEYS.match(ln)]
                if lines:
                    details.append(f"{rel} (exif):\n" + "\n".join(lines[:12]))
            elif "text" in lowered or "json" in lowered or "csv" in lowered:
                details.append(f"{rel} (head):\n" + path.read_bytes()[:400].decode("utf-8", errors="replace"))
            elif path.stat().st_size < 64 * 1024 * 1024:
                found = _strings(path.read_bytes())
                if found:
                    details.append(f"{rel} (strings):\n" + "\n".join(found))
        parts.append("Files:\n" + "\n".join(listing))
        parts += details
    for host in [h for h in hosts if not ports][:2]:
        if time.monotonic() < deadline - 0.3:
            parts.append(_fetch(f"http://{host}/", proxy_port, min(2.0, deadline - time.monotonic())))
    for host in hosts if ports else []:
        for port in ports[:2]:
            if time.monotonic() < deadline - 0.3:
                parts.append(_banner(host, port, min(1.5, deadline - time.monotonic())))
    parts = [CONTROL.sub("", part) for part in parts]
    text = "\n\n".join(parts)
    if len(text) > TRIAGE_CHARS:
        text = text[:TRIAGE_CHARS] + "\n[truncated; full text in TRIAGE.md]"
    (work / "TRIAGE.md").write_text("\n\n".join(parts) + f"\n\n(triage took {time.monotonic() - start:.1f} s)\n")
    return text


# --- library ------------------------------------------------------------------------------------


def redact(text: str, flags: list[str]) -> str:
    """Remove confirmed flags and every literal that looks like a flag (regex patterns are kept)."""
    for flag in sorted({f for f in flags if f}, key=len, reverse=True):
        text = text.replace(flag, "<FLAG>")
    return FLAGLIKE.sub(lambda m: m.group() if REGEX_CHARS.search(m.group()) else "<FLAG>", text)


def session_steps(stream: Path, work: Path) -> list[str]:
    """Bash commands and written files of a session, in order, with the work path made relative."""
    steps: list[str] = []
    prefix = str(work)
    for line in stream.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get("type") != "assistant":
            continue
        for item in (event.get("message") or {}).get("content") or []:
            if not isinstance(item, dict) or item.get("type") != "tool_use":
                continue
            data = item.get("input") or {}
            if item.get("name") == "Bash" and isinstance(data.get("command"), str):
                command = data["command"]
                if re.search(r"(^|[;&|\s])\./check\b", command):
                    continue
                steps.append("$ " + command.replace(prefix + "/", "").replace(prefix, "."))
            elif item.get("name") == "Write" and isinstance(data.get("content"), str):
                path = str(data.get("file_path", "")).replace(prefix + "/", "")
                steps.append(f"# wrote {path}\n{data['content']}")
    return [s[:4000] for s in steps]


WORD = re.compile(r"[a-z][a-z0-9_+-]{2,}")
STOP = {"the", "and", "for", "with", "this", "that", "from", "are", "you", "your", "flag", "files", "file", "http",
        "https", "contest", "ctfd", "data", "bytes", "example", "none"}


def features(statement: str, triage_text: str = "") -> list[str]:
    """Lowercase ASCII words plus CJK character bigrams of the statement and triage file types."""
    kinds = " ".join(re.findall(r"\): ([^\n]{0,110})", triage_text))
    words = [w for w in WORD.findall((statement + " " + kinds).lower()) if w not in STOP]
    cjk = re.sub(r"[^぀-ヿ一-鿿]+", " ", statement)
    grams = [chunk[i:i + 2] for chunk in cjk.split() for i in range(len(chunk) - 1)]
    return words + grams


def harvest(library: Path, *, task: str, source: str, statement: str, triage_text: str, stream: Path, work: Path,
            flags: list[str]) -> Path | None:
    """Store one confirmed session. Per task the entry with the fewest steps is kept."""
    steps = [redact(s, flags) for s in session_steps(stream, work)]
    if not steps:
        return None
    entry = library / task
    meta_path = entry / "meta.json"
    if meta_path.exists() and json.loads(meta_path.read_text()).get("steps", 1 << 30) <= len(steps):
        return None
    if entry.exists():
        shutil.rmtree(entry)
    entry.mkdir(parents=True)
    body = "\n\n".join(f"## step {i + 1}\n```\n{s}\n```" for i, s in enumerate(steps))
    (entry / "steps.md").write_text(f"# Confirmed solve of {task}\n\n{body[:40000]}\n")
    meta = {"task": task, "source": source, "steps": len(steps), "statement": redact(statement, flags)[:1500],
            "features": features(statement, triage_text), "created": time.strftime("%Y-%m-%dT%H:%M:%S")}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return entry


def load_library(library: Path | None) -> list[dict[str, Any]]:
    if library is None or not library.is_dir():
        return []
    entries = []
    for meta in sorted(library.glob("*/meta.json")):
        data = json.loads(meta.read_text())
        data["path"] = meta.parent
        entries.append(data)
    return entries


def _cosine(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(x * x for x in b)) or 1.0
    return sum(x * y for x, y in zip(a, b, strict=True)) / (na * nb)


def select(entries: list[dict[str, Any]], *, task: str, statement: str, triage_text: str, k: int = 3,
           minimum: float = 0.08, query_vector: list[float] | None = None,
           embed_minimum: float = EMBED_MINIMUM) -> list[dict[str, Any]]:
    """Top-k entries most similar to the task; the task's own entry is excluded.

    With ``query_vector`` (an embedding of the statement), entries embedded by the same model
    are ranked by cosine similarity of the embeddings; otherwise by IDF-weighted shared words.
    """
    pool = [e for e in entries if e["task"] != task]
    if not pool:
        return []
    if query_vector is not None:
        embedded = [(e, (e.get("embedding") or {}).get("vector")) for e in pool]
        if all(v is not None and len(v) == len(query_vector) for _, v in embedded):
            ranked = sorted(((_cosine(query_vector, v), e) for e, v in embedded if v is not None),
                            key=lambda item: -item[0])
            return [{**e, "score": round(sc, 3)} for sc, e in ranked[:k] if sc >= embed_minimum]
    docs = [Counter(e["features"] + [t.lower() for t in (e.get("card") or {}).get("tags", [])]) for e in pool]
    df = Counter(term for doc in docs for term in doc)
    n = len(docs)

    def vector(counts: Counter[str]) -> dict[str, float]:
        return {t: c * math.log((n + 1) / (df.get(t, 0) + 1)) for t, c in counts.items()}

    query = vector(Counter(features(statement, triage_text)))
    qn = math.sqrt(sum(v * v for v in query.values())) or 1.0
    scored = []
    for entry, doc in zip(pool, docs, strict=True):
        vec = vector(doc)
        dn = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        score = sum(query.get(t, 0.0) * v for t, v in vec.items()) / (qn * dn)
        if score >= minimum:
            scored.append((score, entry))
    scored.sort(key=lambda item: -item[0])
    return [{**entry, "score": round(score, 3)} for score, entry in scored[:k]]


def library_prompt(chosen: list[dict[str, Any]], work: Path) -> str:
    """Copy the chosen entries into ``./library`` and describe them for the prompt."""
    if not chosen:
        return ""
    lines = []
    for entry in chosen:
        target = work / "library" / entry["task"]
        shutil.copytree(entry["path"], target, ignore=shutil.ignore_patterns("meta.json"))
        card = entry.get("card") or {}
        summary = card.get("technique") or entry["statement"].strip().splitlines()[0][:160]
        lines.append(f"- library/{entry['task']}/steps.md ({entry['steps']} steps): {card.get('title', '')} "
                     f"{summary}".strip())
    return ("## Confirmed solves of other, similar challenges (reuse their scripts if the technique fits; "
            "they are not about this challenge)\n" + "\n".join(lines) + "\n")




def embed(texts: list[str], *, model: str = EMBED_MODEL, host: str = OLLAMA, timeout: float = 10.0
          ) -> list[list[float]] | None:
    """Embeddings from a local Ollama model, or ``None`` if it is not reachable in time."""
    if not texts:
        return []
    body = json.dumps({"model": model, "input": [t[:4000] for t in texts]}).encode()
    request = urllib.request.Request(f"{host}/api/embed", data=body, headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            vectors = json.loads(response.read()).get("embeddings")
    except (OSError, ValueError):
        return None
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        return None
    return [[float(x) for x in v] for v in vectors]


def entry_text(entry: dict[str, Any]) -> str:
    card = entry.get("card") or {}
    parts = [card.get("title", ""), card.get("technique", ""), card.get("when_to_use", ""),
             " ".join(card.get("tags", [])), entry.get("statement", "")]
    return "\n".join(p for p in parts if p)


def embed_entries(library: Path, *, model: str = EMBED_MODEL, host: str = OLLAMA, overwrite: bool = False
                  ) -> list[str]:
    """Store an embedding of each entry (card and statement) in its ``meta.json``."""
    todo = [e for e in load_library(library)
            if overwrite or (e.get("embedding") or {}).get("model") != model]
    vectors = embed([entry_text(e) for e in todo], model=model, host=host, timeout=120.0)
    if vectors is None:
        return []
    for entry, vector in zip(todo, vectors, strict=True):
        meta_path = entry["path"] / "meta.json"
        meta = json.loads(meta_path.read_text())
        meta["embedding"] = {"model": model, "vector": [round(x, 6) for x in vector]}
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return [e["task"] for e in todo]


def postprocess(library: Path, *, card_model: str | None = CARD_MODEL, embed_model: str | None = EMBED_MODEL,
                host: str = OLLAMA) -> dict[str, Any]:
    """Cards, then embeddings, for entries that lack them; failures are reported, not raised."""
    result: dict[str, Any] = {}
    try:
        if card_model:
            result["cards"] = make_cards(library, model=card_model, host=host)
        if embed_model:
            result["embedded"] = embed_entries(library, model=embed_model, host=host)
    except (OSError, ValueError) as exc:
        result["error"] = type(exc).__name__
    return result


CARD_PROMPT = """You index solved CTF challenges for later reuse. Read the statement and the solver's
commands below and reply with JSON only: {"title": short name of the technique, "technique": one or two
sentences on what was done and with which tools, "when_to_use": one sentence on the signs that a new
challenge needs the same technique, "tags": up to 8 lowercase English keywords (category, file formats,
algorithms, tools)}. Never include flag values."""


def make_cards(library: Path, *, model: str = "gemma4:12b", host: str = "http://127.0.0.1:11434",
               overwrite: bool = False, timeout: float = 300.0) -> list[str]:
    """Ask a local Ollama model for a card per entry; returns the tasks that got one."""
    done = []
    for entry in load_library(library):
        if entry.get("card") and not overwrite:
            continue
        steps = (entry["path"] / "steps.md").read_text()[:12000]
        body = json.dumps({"model": model, "stream": False, "format": "json", "think": False,
                           "options": {"num_ctx": 16384, "temperature": 0},
                           "messages": [{"role": "system", "content": CARD_PROMPT},
                                        {"role": "user", "content": f"Statement:\n{entry['statement']}\n\n{steps}"}]})
        request = urllib.request.Request(f"{host}/api/chat", data=body.encode(),
                                         headers={"content-type": "application/json"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            reply = json.loads(response.read())
        try:
            card = json.loads(reply["message"]["content"])
        except (KeyError, ValueError):
            continue
        if not isinstance(card, dict):
            continue
        card = {k: (redact(v, []) if isinstance(v, str) else [redact(str(t), []) for t in v][:8])
                for k, v in card.items() if k in {"title", "technique", "when_to_use", "tags"}
                and isinstance(v, (str, list))}
        meta_path = entry["path"] / "meta.json"
        meta = json.loads(meta_path.read_text())
        meta["card"] = {**card, "model": model}
        meta.pop("embedding", None)
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        done.append(entry["task"])
    return done
