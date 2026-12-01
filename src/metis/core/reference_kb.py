"""MUNIN reference layer: technique cards abstracted from public write-ups.

MUNIN's verified layer (``munin_cards``) only accepts cards from runs that METIS itself solved
and had officially verified. The reference layer holds everything learned *outside* METIS:
public write-ups, official explanations and example problems, abstracted into short cards.
Reference cards are never evidence and never enter ``munin_cards``; they are offered beside
verified cards, clearly labelled, and only to practice/competition runs.

Cards are Markdown files in ``knowledge/reference`` (shipped with the repository), plus an
optional local overlay in ``.metis-state/kb/sources`` for private cards; ``METIS_REFERENCE_KB``
replaces both. The technique cards METIS learned from its own solves on any machine, exported to
``writeups/KNOWLEDGE.md`` and shipped with the repository, are read too, so knowledge accumulated
elsewhere is available at startup without a local ``munin_cards`` database. Each of those cards
keeps its write-up as its source (``alpacahack-daily/foo.md``), so ``--exclude-reference`` with
that path withholds a problem's own card when it is solved again, and write-ups listed as
held-out in ``writeups/EVALUATION_SPLIT.json`` are never read. This fails closed: without a valid
manifest no learned card is loaded, and a card is loaded only if its source is listed as practice.
A card is::

    ### [Category] Title
    - 見分け方: how to recognise the pattern
    - 解法: method
    - 落とし穴: pitfalls (decoys, answer-format traps)
    - 出典: source URLs

A file may declare tags for contest profiles with a line ``<!-- kb-tags: jp beginner -->``,
or a ``tags.json`` next to the files may map file names to tag strings.

Ranking is field-weighted BM25 over ASCII words, whole katakana words and CJK bigrams, so a
Japanese statement matches without choosing keywords. The run's title matching a card title
dominates (contest organisers reuse and adapt past problems).
"""

from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import posixpath
import re
from dataclasses import dataclass, field
from pathlib import Path


def _bundled_library() -> Path:
    """The shipped cards: package data in an installed wheel, else the checkout's knowledge/reference."""
    packaged = Path(__file__).resolve().parents[1] / "knowledge_reference"
    return packaged if packaged.is_dir() else Path(__file__).resolve().parents[3] / "knowledge" / "reference"


def _repository_knowledge() -> Path:
    """writeups/KNOWLEDGE.md of the checkout (absent from an installed wheel)."""
    return Path(__file__).resolve().parents[3] / "writeups" / "KNOWLEDGE.md"


# The bundled library resolves independently of cwd; the private overlay is per working directory.
DEFAULT_DIRS = (_bundled_library(), Path(".metis-state/kb/sources"), _repository_knowledge())
KNOWLEDGE_FILE = "KNOWLEDGE.md"
KNOWLEDGE_CATEGORY = re.compile(r"^## (pwn|rev|web|crypto|forensics|misc)\s*$")
KNOWLEDGE_CARD = re.compile(r"^### (?P<title>.+?)（(?P<outcome>[^（）]+)）(?: — \[出典\]\((?P<source>[^()]*)\))?\s*$")
KNOWLEDGE_FIELDS = {"適用条件": "recognize", "失敗理由": "pitfalls", "根拠": "other"}
FIELD_WEIGHT = {"title": 4.0, "recognize": 2.5, "method": 1.5, "pitfalls": 1.2, "other": 0.8}
FIELD_NAMES = {"見分け方": "recognize", "解法": "method", "落とし穴": "pitfalls",
               "recognize": "recognize", "method": "method", "pitfalls": "pitfalls"}
KNOWN_CATEGORIES = ("Web", "Crypto", "Pwn", "Rev", "Forensics", "Network", "Programming", "Misc",
                    "OSINT", "Trivia", "AI対策")
# METIS categories -> card categories (and how strongly they apply)
METIS_TO_CARD = {
    "crypto": {"Crypto": 1.0},
    "web": {"Web": 1.0},
    "pwn": {"Pwn": 1.0},
    "rev": {"Rev": 1.0, "Pwn": 0.3},
    "forensics": {"Forensics": 1.0, "Network": 0.8},
    "misc": {"Misc": 1.0, "Programming": 0.9, "OSINT": 0.7},
    "network": {"Network": 1.0, "Forensics": 0.6},
    "osint": {"OSINT": 1.0},
    "programming": {"Programming": 1.0, "Misc": 0.6},
}
EXTENSION_TO_CARD = {
    ".pcap": "Network", ".pcapng": "Network", ".cap": "Network",
    ".db": "Forensics", ".sqlite": "Forensics", ".sqlite3": "Forensics", ".img": "Forensics",
    ".dd": "Forensics", ".raw": "Forensics", ".mem": "Forensics", ".vmem": "Forensics",
    ".e01": "Forensics", ".evtx": "Forensics", ".vhd": "Forensics", ".vhdx": "Forensics",
    ".png": "Forensics", ".jpg": "Forensics", ".jpeg": "Forensics", ".gif": "Forensics",
    ".bmp": "Forensics", ".wav": "Forensics", ".mp3": "Forensics", ".pdf": "Forensics",
    ".docx": "Forensics", ".xlsx": "Forensics", ".eml": "Forensics",
    ".c": "Programming", ".py": "Programming", ".elf": "Pwn", ".exe": "Rev", ".apk": "Rev",
    ".jar": "Rev", ".class": "Rev", ".pyc": "Rev", ".wasm": "Rev", ".js": "Web", ".php": "Web",
}
# Contest families: tag -> multiplier. Chosen per run with --contest or METIS_KB_PROFILE.
PROFILES: dict[str, dict[str, float]] = {
    "mod": {"mod": 1.25, "osint": 1.05},
    "jp": {"jp": 1.15},
    "beginner": {"beginner": 1.15},
    "intl": {"intl": 1.1, "classic": 1.05},
}
CARD_RE = re.compile(r"^#{2,4} \[([^\]]+)\]\s*(.*)$")
FIELD_RE = re.compile(r"^- ([^:：]{1,24})[:：]\s*(.*)$")
TAGS_RE = re.compile(r"<!-- kb-tags: (.*?) -->")
ASCII_RE = re.compile(r"[a-z0-9_][a-z0-9_.+-]*")
CJK_RE = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]+")
KATAKANA_RE = re.compile(r"[゠-ヿー]{3,}")
KATAKANA_ONLY = re.compile(r"[゠-ヿー]+")
STOP = {"the", "a", "an", "of", "to", "and", "or", "in", "is", "it", "for", "on", "with", "flag",
        "ctf", "file", "です", "ます", "して", "した", "する", "ださ", "くだ", "さい", "てく"}
KATAKANA_STOP = {"ファイル", "フラグ", "データ", "プログラム", "コード", "サーバー", "サーバ",
                 "ネットワーク", "メッセージ", "ページ", "ユーザー"}
COMMON_BIGRAM_RATIO = 0.08
TREAT_AS = "reference from public write-ups (not evidence); confirm against the challenge itself"


def tokens(text: str) -> list[str]:
    """ASCII words (with a digit-stripped variant), whole katakana words and CJK bigrams."""
    text = text.lower()
    out: list[str] = []
    for word in ASCII_RE.findall(text):
        word = word.strip(".+-")
        if len(word) < 2 or word in STOP:
            continue
        out.append("a:" + word)
        base = word.rstrip("0123456789")
        if len(base) >= 3 and base != word:
            out.append("a:" + base)
    for kata in KATAKANA_RE.findall(text):
        if kata not in KATAKANA_STOP:
            out.append("k:" + kata)
    for run in CJK_RE.findall(text):
        if len(run) == 1:
            out.append(run)
        for i in range(len(run) - 1):
            bigram = run[i:i + 2]
            if bigram in STOP:
                continue
            out.append(("kb:" + bigram) if KATAKANA_ONLY.fullmatch(bigram) else bigram)
    return out


# Japanese CTF vocabulary -> the ASCII terms cards usually use. Applied to queries only.
SYNONYMS = {
    "ヴィジュネル": "vigenere vigenère", "ヴィジュネール": "vigenere", "ビジュネル": "vigenere",
    "シーザー": "caesar rot", "カエサル": "caesar", "換字": "substitution", "転置": "transposition",
    "プレイフェア": "playfair", "モールス": "morse", "アフィン": "affine", "排他的論理和": "xor",
    "楕円曲線": "ecc elliptic", "素因数分解": "factor factordb", "公開鍵": "rsa", "離散対数": "discrete log",
    "ハッシュ": "hash md5 sha", "乱数": "prng random", "線形合同": "lcg",
    "パケットキャプチャ": "pcap wireshark tshark", "パケット": "pcap", "名前解決": "dns", "ドメイン": "dns domain",
    "メール": "smtp eml email", "無線": "wifi wpa", "証明書": "tls x509 certificate",
    "フィボナッチ": "fibonacci", "素数": "prime", "迷路": "maze bfs", "数独": "sudoku z3",
    "画像": "image png jpeg exif", "写真": "image jpeg exif", "音声": "audio wav spectrogram",
    "メタデータ": "exif metadata", "ステガノ": "steganography lsb steghide", "破損": "header magic repair",
    "開けな": "header magic repair corrupted", "削除": "deleted recover", "データベース": "sqlite",
    "メモリ": "memory volatility", "ディスク": "disk image ntfs", "ログ": "log", "マクロ": "vba macro olevba",
    "実行ファイル": "exe elf pe binary", "パスワード": "password strings crack", "逆アセンブル": "disassemble ghidra",
    "バッファ": "buffer overflow bof", "書式": "format string", "シェル": "shell",
    "クッキー": "cookie", "セッション": "session cookie jwt", "管理者": "admin", "ログイン": "login sqli",
    "ソース": "source comment html", "隠": "hidden comment", "灯台下暗し": "source html comment robots",
    "フライト": "flight adsb flightradar24", "飛行機": "aircraft flight registration", "空港": "airport flight",
    "便名": "flight number iata", "船": "ship ais vessel", "位置": "geolocation coordinates", "場所": "geolocation",
    "投稿": "sns post", "絵画": "painting image steganography", "作品": "artwork image",
    # OT/ICS vocabulary in MOD-style statements (2026-11-29: the #25 brief offered login cards instead).
    "インターロック": "ics plc scada interlock", "制御系": "ics plc scada", "制御ネットワーク": "ics plc scada",
    "センサ": "sensor ics plc modbus", "主装置": "plc ics", "弁": "valve ics plc", "ポンプ": "pump ics plc",
    "独自プロトコル": "custom protocol checksum crc", "チャレンジ": "challenge response nonce",
    "応答": "response", "検査値": "checksum crc", "チェックサム": "checksum crc",
}


# A small RSA public exponent written as a number ("e = 5", "公開指数が 3") or in English ("small e",
# "low public exponent"). The tokenizer drops one-letter words and bare digits, so without this the
# strongest cue in such a statement reaches no card (docs/reports/munin-small-e-eval-2026-11-30.md).
# An integer only: "e=3.14" and "e=3e5" are not exponents (a sentence-ending "e = 3." still is).
_INTEGER_END = r"(?!\d|\.\d|[eE][+-]?\d)"
SMALL_EXPONENT_RE = re.compile(
    r"(?<![A-Za-z0-9_])e\s*[=:＝]\s*(\d{1,2})" + _INTEGER_END
    + r"|公開指数\s*(?:が|は|[=:＝])?\s*(\d{1,2})" + _INTEGER_END
    + r"|\bsmall\s+e\b|\b(?:small|low)\s+(?:public\s+)?exponent\b", re.IGNORECASE)
# The cue counts only in an RSA statement, so "e = 3" in other contexts (Euler's number, a field
# named e) adds nothing.
RSA_CONTEXT_RE = re.compile(r"\brsa\b|公開鍵|公開指数|\bpublic\s+exponent\b|\bmodulus\b", re.IGNORECASE)
SMALL_EXPONENT_TERMS = "e が小さく 整数の e 乗根"


def _small_exponent(text: str) -> bool:
    if not RSA_CONTEXT_RE.search(text):
        return False
    for match in SMALL_EXPONENT_RE.finditer(text):
        value = match.group(1) or match.group(2)
        if value is None or 2 <= int(value) <= 17:
            return True
    return False


def expand_query(text: str) -> str:
    extra = [value for key, value in SYNONYMS.items() if key in text]
    if _small_exponent(text):
        extra.append(SMALL_EXPONENT_TERMS)
    return text + (" " + " ".join(extra) if extra else "")


def _query_weight(term: str) -> float:
    if term.startswith("a:"):
        return 2.0
    if term.startswith("k:"):
        return 1.5
    if term.startswith("kb:"):
        return 0.3
    return 1.0


def normalize_category(raw: str) -> str:
    for name in KNOWN_CATEGORIES:
        if raw.lower().startswith(name.lower()):
            return name
    return raw.strip()


def categories_of(raw: str) -> frozenset[str]:
    found = {name for name in KNOWN_CATEGORIES if name.lower() in raw.lower()}
    return frozenset(found or {raw.strip()})


@dataclass
class ReferenceCard:
    key: str
    category: str
    categories: frozenset[str]
    title: str
    source: str
    section: str
    tags: frozenset[str]
    fields: dict[str, str] = field(default_factory=dict)

    def summary(self, limits: tuple[int, int, int] = (160, 260, 200)) -> dict:
        return {"key": self.key, "category": self.category, "title": self.title,
                "recognize": _clip(self.fields.get("recognize", ""), limits[0]),
                "method": _clip(self.fields.get("method", ""), limits[1]),
                "pitfalls": _clip(self.fields.get("pitfalls", ""), limits[2]),
                "source": self.source, "tier": "reference", "treat_as": TREAT_AS}


def _clip(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def parse_cards(text: str, *, source: str, file_tags: frozenset[str] = frozenset()) -> list[ReferenceCard]:
    cards: list[ReferenceCard] = []
    current: dict | None = None
    section = ""
    tags = file_tags

    def close() -> None:
        if current is None:
            return
        digest = hashlib.sha256(f"{source}\0{current['title']}\0{current['category']}".encode()).hexdigest()
        cards.append(ReferenceCard(
            key=digest[:12], category=normalize_category(current["category"]),
            categories=categories_of(current["category"]), title=current["title"], source=source,
            section=section, tags=tags, fields=dict(current["fields"])))

    for line in text.splitlines():
        found_tags = TAGS_RE.search(line)
        if found_tags:
            tags = file_tags | frozenset(found_tags.group(1).split())
            continue
        card = CARD_RE.match(line)
        if card:
            close()
            current = {"category": card.group(1), "title": card.group(2).strip(),
                       "fields": collections.defaultdict(str)}
            continue
        if line.startswith("#"):
            close()
            current = None
            if line.startswith("## "):
                section = line[3:].strip()
            continue
        if current is None:
            continue
        item = FIELD_RE.match(line)
        if item:
            name = item.group(1).strip()
            key = next((value for prefix, value in FIELD_NAMES.items() if name.startswith(prefix)), "other")
            current["fields"][key] += " " + item.group(2)
        else:
            current["fields"]["other"] += " " + line
    close()
    return [card for card in cards if len(card.title) >= 3]


def canonical_source(path: str) -> str | None:
    """A write-up path as the split manifest spells it (``ctf/problem.md``), or None if it is not one.

    Absolute paths, parent references, backslashes and non-Markdown files are rejected, so two
    spellings of the same file (``./a/b.md``, ``a//b.md``) compare equal and nothing escapes writeups/.
    """
    text = path.strip()
    if not text or "\\" in text or text.startswith("/") or "\0" in text:
        return None
    normalized = posixpath.normpath(text)
    if normalized.startswith("../") or normalized in {".", ".."} or not normalized.endswith(".md"):
        return None
    return normalized


def evaluation_split(knowledge: Path) -> tuple[frozenset[str], frozenset[str]] | None:
    """(practice, held-out) write-ups from writeups/EVALUATION_SPLIT.json, or None if it cannot be trusted.

    A missing, unreadable or malformed manifest yields None, and then no learned card is loaded:
    without it, held-out material cannot be told apart from practice material.
    """
    split = knowledge.parent / "EVALUATION_SPLIT.json"
    try:
        data = json.loads(split.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    groups: list[frozenset[str]] = []
    for name in ("practice", "heldout"):
        entries = data.get(name)
        if not isinstance(entries, list):
            return None
        paths = set()
        for item in entries:
            if not isinstance(item, dict) or not isinstance(item.get("writeup"), str):
                return None
            canonical = canonical_source(item["writeup"])
            if canonical is None:
                return None
            paths.add(canonical)
        groups.append(frozenset(paths))
    return groups[0], groups[1]


def parse_knowledge(text: str, *, practice: frozenset[str] | set[str],
                    heldout: frozenset[str] | set[str] = frozenset()) -> list[ReferenceCard]:
    """Cards of writeups/KNOWLEDGE.md: the summary is the method, 適用条件 how to recognise it.

    Fails closed: a card is kept only if its source is a canonical write-up path listed as practice
    and not listed as held-out. Cards without a source, or with an unlisted one, are dropped.
    """
    cards: list[ReferenceCard] = []
    category = ""
    current: dict | None = None

    def close() -> None:
        if current is None or not category:
            return
        source = canonical_source(current["source"])
        if source is None or source not in practice or source in heldout:
            return
        title = current["title"] if current["outcome"] == "成功" else f"{current['title']}（{current['outcome']}）"
        digest = hashlib.sha256(f"{source}\0{title}\0{category}".encode()).hexdigest()
        fields = {k: v.strip() for k, v in current["fields"].items()}
        cards.append(ReferenceCard(key=digest[:12], category=normalize_category(category),
                                   categories=categories_of(category), title=title,
                                   source=source, section="writeups",
                                   tags=frozenset({"writeups"}), fields=fields))

    for line in text.splitlines():
        found = KNOWLEDGE_CATEGORY.match(line)
        if found:
            close()
            current = None
            category = found.group(1)
            continue
        card = KNOWLEDGE_CARD.match(line)
        if card and category:
            close()
            current = {"title": card["title"].strip(), "outcome": card["outcome"], "source": card["source"] or "",
                       "fields": collections.defaultdict(str)}
            continue
        if line.startswith("#"):
            close()
            current = None
            continue
        if current is None or not line.strip() or line.startswith("<!--"):
            continue
        item = FIELD_RE.match(line)
        if item:
            key = next((v for k, v in KNOWLEDGE_FIELDS.items() if item.group(1).strip().startswith(k)), "other")
            current["fields"][key] += " " + item.group(2)
        else:
            current["fields"]["method"] += " " + line
    close()
    return [card for card in cards if len(card.title) >= 3]


class ReferenceLibrary:
    def __init__(self, cards: list[ReferenceCard]):
        self.cards = cards
        self._docs: list[dict[str, collections.Counter]] = []
        document_frequency: collections.Counter = collections.Counter()
        for card in cards:
            doc = {"title": collections.Counter(tokens(card.title))}
            for name, text in card.fields.items():
                doc[name] = collections.Counter(tokens(text))
            self._docs.append(doc)
            seen: set[str] = set()
            for counter in doc.values():
                seen.update(counter)
            document_frequency.update(seen)
        total = max(1, len(cards))
        self._idf = {term: math.log(1 + (total - df + 0.5) / (df + 0.5))
                     for term, df in document_frequency.items()}
        self._ratio = {term: df / total for term, df in document_frequency.items()}
        self._avg = {name: (sum(sum(doc.get(name, {}).values()) for doc in self._docs) / total) or 1.0
                     for name in FIELD_WEIGHT}

    @classmethod
    def load(cls, directory: Path | None = None) -> ReferenceLibrary:
        return cls(load_cards(directory))

    def _score(self, query: list[str], index: int, k1: float = 1.2, b: float = 0.6) -> float:
        doc = self._docs[index]
        total = 0.0
        for term in set(query):
            idf = self._idf.get(term)
            if not idf:
                continue
            if (len(self.cards) >= 50 and not term.startswith(("a:", "k:"))
                    and self._ratio.get(term, 0.0) > COMMON_BIGRAM_RATIO):
                continue  # ubiquitous bigram (only meaningful in a large library)
            weight = _query_weight(term)
            for name, field_weight in FIELD_WEIGHT.items():
                counter = doc.get(name)
                if not counter or term not in counter:
                    continue
                tf, length = counter[term], sum(counter.values())
                total += weight * field_weight * idf * tf * (k1 + 1) / (
                    tf + k1 * (1 - b + b * length / self._avg[name]))
        return total

    def rank(self, *, title: str = "", text: str = "", categories: list[str] | None = None,
             artifacts: list[str] | None = None, contest: str | None = None,
             limit: int = 3, exclude_sources: frozenset[str] | set[str] = frozenset()) -> list[dict]:
        if not 1 <= limit <= 20:
            raise ValueError("invalid reference search bounds")
        if contest is not None and contest not in PROFILES:
            raise ValueError("unknown contest profile: " + contest)
        artifacts = [re.sub(r"^\d+-", "", name) for name in (artifacts or [])]
        query = tokens(expand_query(" ".join([title] * 3 + [text] + artifacts)))
        boost: dict[str, float] = collections.defaultdict(float)
        for category in categories or []:
            for name, value in METIS_TO_CARD.get(str(category).lower(), {}).items():
                boost[name] = max(boost[name], value)
        for name in artifacts:
            mapped = EXTENSION_TO_CARD.get(Path(name.lower()).suffix)
            if mapped:
                boost[mapped] = max(boost[mapped], 0.8)
        declared = re.search(r"分野[:：]\s*([A-Za-z]+)", text)
        if declared:
            boost[normalize_category(declared.group(1).capitalize())] = 1.2
        profile = PROFILES.get(contest or "", {})
        stem = title.strip()
        scored = []
        for index, card in enumerate(self.cards):
            if card.source in exclude_sources:
                continue  # withheld before ranking and dedupe, so allowed cards fill the slots
            score = self._score(query, index)
            bonus = 50.0 if len(stem) >= 2 and stem in card.title else 0.0
            if score <= 0 and not bonus:
                continue
            multiplier = 1.0 + 0.35 * max((boost.get(name, 0.0) for name in card.categories), default=0.0)
            if boost and not (card.categories & set(boost)):
                multiplier *= 0.75
            for tag, value in profile.items():
                if tag in card.tags:
                    multiplier *= value
            if "meta" in card.tags:
                multiplier *= 0.6
            scored.append((score * multiplier + bonus, index))
        scored.sort(key=lambda item: -item[0])
        results: list[dict] = []
        seen_titles: list[set[str]] = []
        for score, index in scored:
            card = self.cards[index]
            words = set(tokens(re.sub(r"（[^）]*）|\([^)]*\)", "", card.title)))
            if any(words and len(words & other) / len(words | other) > 0.7 for other in seen_titles):
                continue  # near-duplicate of a card already offered (e.g. a 補足 card)
            seen_titles.append(words)
            results.append({**card.summary(), "score": round(score, 2)})
            if len(results) >= limit:
                break
        return results


def library_dirs() -> list[Path]:
    configured = os.environ.get("METIS_REFERENCE_KB")
    if configured:
        return [Path(part).expanduser() for part in configured.split(os.pathsep) if part]
    return list(DEFAULT_DIRS)


def load_cards(directory: Path | None = None) -> list[ReferenceCard]:
    directories = [directory] if directory is not None else library_dirs()
    cards: list[ReferenceCard] = []
    for base in directories:
        if base.is_file() and base.name == KNOWLEDGE_FILE:
            split = evaluation_split(base)
            if split is not None:  # no trusted manifest: load no learned card at all
                cards.extend(parse_knowledge(base.read_text(encoding="utf-8"), practice=split[0], heldout=split[1]))
            continue
        if base.is_file():
            files = [base]
            tag_map: dict[str, str] = {}
        elif base.is_dir():
            files = sorted(base.glob("*.md"))
            tag_file = base / "tags.json"
            tag_map = json.loads(tag_file.read_text(encoding="utf-8")) if tag_file.is_file() else {}
        else:
            continue
        for path in files:
            tags = frozenset(str(tag_map.get(path.name, "")).split())
            cards.extend(parse_cards(path.read_text(encoding="utf-8"), source=path.name, file_tags=tags))
    return cards


_CACHE: dict[tuple, ReferenceLibrary] = {}


def cached_library(directory: Path | None = None) -> ReferenceLibrary:
    directories = [directory] if directory is not None else library_dirs()
    signature: list[tuple[str, int]] = []
    for base in directories:
        paths = [base] if base.is_file() else sorted(base.glob("*")) if base.is_dir() else []
        signature.extend((str(path), path.stat().st_mtime_ns) for path in paths if path.is_file())
    key = tuple(signature)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = ReferenceLibrary(load_cards(directory))
    return _CACHE[key]


# Stage B of docs/plans/2026-11-29-u25-countermeasures.md: the two method rules could not be made
# retrievable without copying one case's wording (docs/reports/munin-case-eval-2026-11-29.md section 5),
# so they are printed where a stuck solver looks (`memory search --reference --run` and
# `finding list --run`, the two commands the solver definitions say to run after two failed
# hypotheses) instead of competing in the ranking or riding along with every brief.
METHOD_NOTES = (
    ("部分構造（回転・XOR・加算など）が分かったら、等価な書き方（演算の順序の入れ替え、XOR の内側と外側、"
     "バイト順）をすべて並べ、形ごとの残りの値に候補を照合する。構造が分かるたびに、復元できるかの見積もりも"
     "やり直す。"),
    ("鍵やマスクの導出は、問題の中で既に使われている部品（検査値・ハッシュ・乱数生成器）から先に試し、"
     "汎用の暗号の総当たりは最後にする。自作の実装は公式のテストベクタで確かめてから使う。"),
)


def render_brief(brief: dict) -> str:
    """Text block for pasting into a solver or Codex brief."""
    lines: list[str] = []
    verified = brief.get("verified") or []
    reference = brief.get("reference") or []
    cves = brief.get("cve_leads") or []
    if verified:
        lines.append("【MUNIN 検証済み（METIS が過去に公式判定で解いた手法）】")
        for item in verified:
            card = item.get("card", {})
            lines.append(f"- #{item.get('id')} [{card.get('category')}] {card.get('title')} ({card.get('outcome')})")
            lines.append(f"  {_clip(card.get('summary', ''), 240)}")
            if card.get("conditions"):
                lines.append(f"  適用条件: {_clip(card['conditions'], 160)}")
    if reference:
        lines.append("【MUNIN 参照（公開 writeup 由来。根拠ではない。問題そのもので確かめること）】")
        for number, item in enumerate(reference, 1):
            lines.append(f"{number}. [{item['category']}] {item['title']}  (ref:{item['key']})")
            for label, name in (("見分け方", "recognize"), ("解法", "method"), ("落とし穴", "pitfalls")):
                if item.get(name):
                    lines.append(f"   {label}: {item[name]}")
    if cves:
        lines.append("【既知の CVE（ローカルの CVE 索引。製品名の一致だけで、適用は未確認）】")
        for item in cves:
            lines.append(f"- {item.get('cve_id')} {item.get('product', '')} CVSS {item.get('cvss', '')} "
                         f"(query: {item.get('query')})")
    findings = brief.get("findings") or []
    if not lines:
        lines.append("【MUNIN】該当するカードなし。")
    if findings:
        lines.append("【この問題の発見（未検証。他の solver・相手の操作者の記録。根拠を自分で確かめること）】")
        lines.append(str(brief.get("findings_notice") or ""))
        for item in findings:
            author = item.get("author", "")
            origin = " / 相手の操作者" if item.get("origin") == "external" else ""
            text = " ".join(str(item.get("text", "")).split())
            lines.append(f"> [{item.get('kind')}] ({author}{origin}) {text}")
    return "\n".join(lines)


def stats(library: ReferenceLibrary) -> dict:
    by_category = collections.Counter(card.category for card in library.cards)
    by_source = collections.Counter(card.source for card in library.cards)
    return {"cards": len(library.cards), "by_category": dict(by_category.most_common()),
            "by_source": dict(by_source.most_common())}


def evaluate(library: ReferenceLibrary) -> dict:
    """Retrieval sanity checks that need no hand-made cases.

    title: a card whose title names a problem (``名前（大会・年）``) must rank first for that name alone.
    recognize: a card's own 見分け方 text alone must bring it into the top 3.
    """
    title_hits = title_total = 0
    misses: list[str] = []
    for card in library.cards:
        name = re.match(r"(.+?)（[^）]*(?:CTF|ctf)[^）]*）", card.title)
        if not name:
            continue
        title_total += 1
        top = library.rank(title=name.group(1).strip(), limit=1)
        if top and top[0]["title"].startswith(name.group(1)):
            title_hits += 1
        elif len(misses) < 10:
            misses.append(name.group(1))
    recognize_hits = recognize_total = 0
    for card in library.cards:
        query = card.fields.get("recognize", "").strip()
        if len(query) < 20:
            continue
        recognize_total += 1
        ranked = library.rank(text=query, limit=5)
        if any(item["key"] == card.key for item in ranked[:3]):
            recognize_hits += 1
    return {"title_top1": f"{title_hits}/{title_total}", "title_misses": misses,
            "recognize_top3": f"{recognize_hits}/{recognize_total}",
            "recognize_top3_rate": round(recognize_hits / max(1, recognize_total), 3)}
