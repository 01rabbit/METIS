#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
機密文書閲覧ゲートウェイ (Classified Document Gateway)

二名承認 (two-person rule) を模した承認フロー。
機密文書を開くには、セッションごとに割り当てられた「異なる二名の決裁者」の
承認が必要になる。各セッションに与えられる申請枠 (quota) は1だけ。

さらに、各決裁者への承認申請には、その場で発行される単回使用の承認鍵 (nonce) が要る。
承認鍵は CHALLENGE で取得し、REQUEST で1回だけ使える(使い回し不可・時間失効なし)。

セッション状態はセッショントークンで識別し、サーバ側で保持する。
"""

import os
import socket
import socketserver
import threading
import time
import secrets
import random

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "9000"))

# flag はコンテナ内のこのパスに置く。配布物には含めない。
FLAG_PATH = os.environ.get("FLAG_PATH", os.path.join(os.path.dirname(__file__), "flag.txt"))

# 承認申請の照合にかかる処理時間(秒)。
APPROVAL_DELAY = float(os.environ.get("APPROVAL_DELAY", "0.1"))

# 決裁者プール(架空・中立のコードネーム)。この中からセッションごとに必要二名を割り当てる。
APPROVERS = ("alpha", "bravo", "charlie", "delta", "echo", "foxtrot")
# 必要な決裁者の人数。
REQUIRED_COUNT = 2

# 1セッションが保持できる未使用nonceの総数の上限(濫発・メモリ肥大の抑制)。
# 正攻法は各決裁者1個=計2個で足りるため、競合(TOCTOU)には影響しない。
MAX_UNUSED_NONCES = int(os.environ.get("MAX_UNUSED_NONCES", "16"))
# 1行の最大バイト数(改行無しの巨大入力で受信バッファを溜め込ませないため)。
MAX_LINE = int(os.environ.get("MAX_LINE", "4096"))

# セッション状態。トークン -> {"used", "approvals", "required", "nonces", "created"}
SESSIONS = {}
SESSION_ORDER = []            # 古いセッションから回収するためのFIFO
# メモリ肥大の抑制(件数超過または寿命超過のセッションを古い順に破棄)。
MAX_SESSIONS = int(os.environ.get("MAX_SESSIONS", "50000"))
SESSION_TTL = float(os.environ.get("SESSION_TTL", "3600"))   # セッションの寿命(秒)
SESSIONS_GUARD = threading.Lock()   # SESSIONS辞書の追加・回収を守るロック


def _new_session():
    token = secrets.token_hex(8)
    required = tuple(sorted(random.sample(APPROVERS, REQUIRED_COUNT)))
    with SESSIONS_GUARD:
        SESSIONS[token] = {
            "used": False,            # 申請枠を使ったか
            "approvals": set(),       # これまでに得た決裁者承認
            "required": required,     # このセッションで必要な決裁者(異なる二名)
            "nonces": {},             # 決裁者 -> 未使用の承認鍵(nonce)の集合
            "created": time.time(),   # 回収判定用の生成時刻
        }
        SESSION_ORDER.append(token)
        # 件数超過、または寿命(SESSION_TTL)超過のセッションを古い順に回収する。
        now = time.time()
        while SESSION_ORDER and (
            len(SESSION_ORDER) > MAX_SESSIONS
            or (now - SESSIONS.get(SESSION_ORDER[0], {}).get("created", now) > SESSION_TTL)
        ):
            old = SESSION_ORDER.pop(0)
            SESSIONS.pop(old, None)
    return token


def _get_session(token):
    with SESSIONS_GUARD:
        return SESSIONS.get(token)


def _read_flag():
    try:
        with open(FLAG_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return "⟦answer:writeups/mod-u25-2026/16-false-testimony-instant/files/server.py#1⟧"


BANNER = (
    "=== 機密文書閲覧ゲートウェイ ===\n"
    "機密文書の閲覧には、セッションごとに定められた異なる二名の決裁者の承認が必要である。\n"
    "各決裁者への承認申請には、その場で発行される承認鍵(nonce)が要る。\n"
    "利用できるコマンド: START / STATUS <token> / CHALLENGE <token> <approver>\n"
    "                    / REQUEST <token> <approver> <nonce> / OPEN <token> / HELP / QUIT\n"
    "まず START でセッションを開始し、STATUS で必要な二名を確認せよ。\n"
)

HELP = (
    "START                              新しいセッションを開始する(申請枠1)。\n"
    "STATUS <token>                     必要な二名・承認済みの決裁者・申請枠の使用状況を表示する。\n"
    "CHALLENGE <token> <approver>       指定した決裁者への承認鍵(単回使用のnonce)を発行する。\n"
    "REQUEST <token> <approver> <nonce> 承認鍵を用いて、その決裁者の承認を1件申請する(申請枠を1消費)。\n"
    "OPEN <token>                       必要な二名の承認が揃っていれば機密文書(flag)を開く。\n"
    "HELP                               このヘルプを表示する。\n"
    "QUIT                               切断する。\n"
    f"決裁者プール: {', '.join(APPROVERS)}\n"
)


def _status_text(s):
    mark = "使用済み" if s["used"] else "未使用"
    approved = ", ".join(sorted(s["approvals"])) if s["approvals"] else "(なし)"
    required = ", ".join(s["required"])
    return (
        f"必要な二名: {required}\n"
        f"承認済みの決裁者: {approved}\n"
        f"申請枠: {mark}\n"
    )


def handle_command(line):
    parts = line.strip().split()
    if not parts:
        return ""
    cmd = parts[0].upper()
    token = parts[1] if len(parts) >= 2 else None

    if cmd == "HELP":
        return HELP
    if cmd == "QUIT":
        return None  # 切断の合図
    if cmd == "START":
        tok = _new_session()
        return (
            "セッションを開始した。\n"
            f"セッショントークン: {tok}\n"
            "STATUS <token> で必要な二名を確認せよ。申請枠は1である。\n"
        )

    if cmd in ("REQUEST", "OPEN", "STATUS", "CHALLENGE"):
        if not token:
            return f"{cmd} にはセッショントークンが必要である。HELP を参照せよ。\n"
        s = _get_session(token)
        if s is None:
            return "不明なセッショントークンである。START からやり直せ。\n"

        if cmd == "STATUS":
            return _status_text(s)

        if cmd == "CHALLENGE":
            approver = parts[2].lower() if len(parts) >= 3 else None
            if not approver:
                return "CHALLENGE には決裁者名が必要である。例: CHALLENGE <token> alpha\n"
            if approver not in APPROVERS:
                return f"決裁者 '{approver}' は存在しない。決裁者プール: {', '.join(APPROVERS)}\n"
            # 未使用の承認鍵が増え続けないよう、セッションごとに総数の上限を設ける。
            if sum(len(v) for v in s["nonces"].values()) >= MAX_UNUSED_NONCES:
                return "未使用の承認鍵が多すぎる。既存の鍵を REQUEST で使い切ってから再発行せよ。\n"
            nonce = secrets.token_hex(4)
            s["nonces"].setdefault(approver, set()).add(nonce)
            return (
                f"決裁者 {approver} への承認鍵を発行した。\n"
                f"承認鍵(nonce): {nonce}\n"
                "この鍵は1回だけ使える。REQUEST <token> <approver> <nonce> で承認を申請せよ。\n"
            )

        if cmd == "REQUEST":
            approver = parts[2].lower() if len(parts) >= 3 else None
            nonce = parts[3] if len(parts) >= 4 else None
            if not approver or not nonce:
                return "REQUEST には決裁者名と承認鍵が必要である。例: REQUEST <token> alpha <nonce>\n"
            if approver not in APPROVERS:
                return f"決裁者 '{approver}' は存在しない。決裁者プール: {', '.join(APPROVERS)}\n"
            # 承認鍵の検証と消費(単回使用・時間失効なし)。
            pool = s["nonces"].get(approver)
            if not pool or nonce not in pool:
                return "承認鍵(nonce)が無効である。CHALLENGE で取得した未使用の鍵を用いよ。\n"
            pool.discard(nonce)                 # 鍵を消費(単回使用)
            if not s["used"]:                   # 申請枠が残っているか確認
                time.sleep(APPROVAL_DELAY)      # 承認権限の照合
                s["used"] = True                # 申請枠を使用済みにし
                s["approvals"].add(approver)    # その決裁者の承認を記録
                return (
                    f"決裁者 {approver} の承認を受理した。\n"
                    + _status_text(s)
                )
            else:
                return "申請枠が残っていない。これ以上は申請できない。\n"

        if cmd == "OPEN":
            if s["approvals"] == set(s["required"]):
                return f"二名承認を確認した。機密文書を開く。\n{_read_flag()}\n"
            else:
                return (
                    "必要な二名の承認が揃っていない。閲覧を拒否する。\n"
                    + _status_text(s)
                )

    return "不明なコマンドである。HELP を参照せよ。\n"


class Handler(socketserver.StreamRequestHandler):
    # 接続のアイドルタイムアウト(秒)。行ごとにリセットされるため、手打ちの対話でも十分。
    # 放置接続(slowloris等)でスレッドが占有され続けないよう短めに取る。
    timeout = 60

    def handle(self):
        try:
            self.wfile.write(BANNER.encode("utf-8"))
            self.wfile.flush()
            while True:
                # 改行無しの巨大入力を溜め込まないよう、1行の読み取りを上限で打ち切る。
                raw = self.rfile.readline(MAX_LINE)
                if not raw:
                    break
                try:
                    line = raw.decode("utf-8", errors="replace")
                except Exception:
                    continue
                out = handle_command(line)
                if out is None:
                    self.wfile.write("切断する。\n".encode("utf-8"))
                    self.wfile.flush()
                    break
                self.wfile.write(out.encode("utf-8"))
                self.wfile.flush()
        except (ConnectionError, socket.timeout):
            pass


class ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 1024


if __name__ == "__main__":
    with ThreadedTCPServer((HOST, PORT), Handler) as server:
        print(f"[*] listening on {HOST}:{PORT} (APPROVAL_DELAY={APPROVAL_DELAY}s)")
        server.serve_forever()
