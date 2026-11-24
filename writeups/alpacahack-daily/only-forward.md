# Only forward

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | only-forward |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:21 JST） |
| Flag | `⟦answer:alpacahack-daily/only-forward.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, format-string, stack-canary, ret2win |
| 問題URL | https://alpacahack.com/daily/challenges/only-forward |
| METIS run | `3f14d11fc8644cea99155dedec7542c3` |

## 概要

最初の read の内容を printf(name) に渡す書式文字列脆弱性で canary と saved rbp をリークし、2 回目の read(256) のスタックオーバーフローで canary を保ったまま非 PIE の win に戻す。

## 解析

vuln() は name[64] を終端なしで read し printf(name)。name は引数 6 番から始まり、%23$p が canary、%24$p が saved rbp。buf は rbp-0x50 で canary まで 72 バイト、read は 256 バイトで ret を上書き可能。PIE 無効で win が固定アドレス。

## 解法

1) %23$p.%24$p を送り canary と rbp を取得。2) 'A'*72 + canary + rbp + (win+5) を送る。win+5 は endbr64;push rbp を飛ばして movaps 向けのスタックアライメントを合わせる。ret ガジェット代わりに使え、leak した rbp を保つので fopen 等のスタックも有効。ローカルは qemu 下の sandbox で偽 flag 取得を確認。

## 使用したスクリプト

- [only-forward-solver.py](files/only-forward/only-forward-solver.py)

## 学び・再利用できる手法

- 書式文字列で canary と rbp を leak してから溢れを使う
- win 直接 ret で SIGSEGV なら win+5 でアライメント調整

- **Format string canary leak then ret2win**（pwn）: printf(buf) で canary と saved rbp を %N$p でリークし、バッファオーバーフローで canary を復元して win に戻る。
  - 適用条件: 書式文字列脆弱性とその後の大きな read、非 PIE の win 関数。
- **Skip function prologue push to fix alignment**（pwn）: ret2win で movaps により SIGSEGV する場合、win+5 (endbr64+push rbp をスキップ) へ飛んでスタックを 16 バイト整列させる。
  - 適用条件: ret ガジェットが使いにくい、win の先頭が endbr64;push rbp。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:21 JST
- 使用アクション数: 18（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×10）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:21 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,357 | `ad8bd7313db393af74ce54de1c50d44cef0aeb5bf0945a27484e996d02f3e2e5` |
| 01-00-only-forward.tar.gz | 4,259 | `cc944ee10a8d93678c66fecc7ba6c8ab96f0733e3af75131f7931cb4bdc05985` |
| .metis-derived/c77f276b525a44df8d6af09841a2bd6f.bin | 30,720 | `f9385d00eac8feede631e231b77a8a94fe7fef049f97a4ba36153eb9cc5af23a` |
| .metis-derived/daa827b130784eeebd44f8078c401dfc.bin | 16,480 | `aa9d1bab4e014be45507e6d985cc5c5f61c3db75e1729457ae9ae1db4df81f57` |
| .metis-remote/c08bd77a6b8c42dea640f19d9331f6d5.recv | 143 | `7dc33b6873f72476d9aca20df9bfe236465d5dc43de6704015c120dc784e91ba` |
| .metis-remote/0663ca89bda845a1873096206243a683.recv | 143 | `d1af48f2968aca179d588cd0511257b008f3e58e2e2b6d83aba15e02ba17d1e3` |

### 接続先

- 34.170.146.252:8073

<sub>METIS writeup — 更新: 2026-11-24 12:21 JST</sub>
