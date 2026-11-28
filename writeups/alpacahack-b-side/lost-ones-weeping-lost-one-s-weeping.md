# Lost One's Weeping

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE 2026-11 |
| 問題番号 | lost-ones-weeping |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | ブロック中 |
| Flag | - |
| タグ | web, xss, charset-restriction, blocked |
| 問題URL | https://alpacahack.com/daily-bside/challenges/lost-ones-weeping |
| METIS run | `263e713ac57643e093ea652a561cfab1` |

## 概要

未解決（保留）。?html= に a〜z と <>() だけを許す innerHTML 反射から XSS を作る問題。実行できる文字列が見つからず、別系統の Codex は提供元のフィルタで解析前に拒否された。

## 解析

nginx は / だけを通し %2f と %5c を落とす。アプリは JSON.stringify した値を innerHTML に入れ、CSP は default-src 'none' と script-src 'unsafe-eval' 'unsafe-inline'。ボットは /flag/in/cookie パスの Cookie を持つ。属性を作るには空白、/、= のいずれかが要り、どれも使えない。

## 解法

試したこと: ソースの静的確認、Chromium 156（--jitless）での約1.6万通りの短い文字列の総当たり（属性付きの要素もスクリプト実行も0件）、express 5 と URLSearchParams の解釈差の確認（差なし）。担当エージェントの1回はモデル側の安全判定で停止した。Codex 別系統は cybersecurity フィルタで拒否された。

## 学び・再利用できる手法

- 文字種制限の XSS は短い総当たりでは足りない。長い列や Chromium 固有の要素も対象にする。
- 配布物に requestbin が無い場合、ボットの外向き通信の有無を先に確かめる。


## METISの記録

- 期間: 2026-11-29 00:40 JST 〜 2026-11-29 01:07 JST
- 使用アクション数: 13（read_only_artifact_analysis ×5, sandboxed_dynamic_execution ×8）

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 01:06 JST | proposed | No attribute-free [a-z<>()] markup found that executes JS via innerHTML in Chromium 156 | Three solver passes: static review; ~16k candidates fuzzed in sandbox chromium with --jitless (0 title changes, 0 elements with attributes); one pass stopped by a model safeguard. Express 5 / URLSearchParams decoding differential not found. |
| 2026-11-29 01:07 JST | proposed | Blocked: no execution primitive found; Codex lane refused by provider cybersecurity filter | Codex CLI 0.172.0 returned 'This content was flagged for possible cybersecurity risk' before any analysis (codex-answer.json empty). Earlier: 3 Claude passes, one stopped by a model safeguard, ~16k-candidate Chromium fuzz found nothing. |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 361,888 | `9dfbe565d7fc358aea0e336cbdfa7a5dbd5e9164c48e67ecb3a3b5fc885beee3` |
| 01-00-lost-ones-weeping.tar.gz | 22,224 | `4adbea6207826d7b2e24ed7d7a7d40ea28dfacc5cb4ab13246e6243a6abbb9c3` |

<sub>METIS writeup — 更新: 2026-11-29 01:08 JST</sub>
