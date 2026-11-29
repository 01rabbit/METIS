# 移行済みのはずだった（Network / 20 点）

- 解答者: Claude solver（ctf-forensics）が独立に取得。提出時は既にチーム正解
- flag: `⟦answer:writeups/mod-u25-2026/20-supposedly-migrated/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）

## 解き方（solver）
- 2 つの keylog を連結して outside.pcap の TLS を復号。www.supplier-gate.jp への `POST /report/submit` は 3 件。
- 2 件は ServerHello の群が 0x11ec（X25519MLKEM768）。1 件（frame 983、port 52914）は ClientHello の key_share が 0x001d（X25519）のみで、サーバも X25519 を選択。同じサーバは他のセッションで 0x11ec を選んでいるので、サーバ非対応ではなく自社側の劣化（監査基準の除外条件に当たらない）。
- inside.pcap の CONNECT から、pc-sekkei-140（設計部）→ px02 経由と特定。応答 HTML の受付番号 R25-1007-FJEWRV。
- api.supplier-gate.jp（curl の自動送信）は対象外。

## 提出
- ⟦answer:writeups/mod-u25-2026/20-supposedly-migrated/writeup.md#1⟧ → already_solved（10:20）
