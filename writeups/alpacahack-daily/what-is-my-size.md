# what-is-my-size

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | what-is-my-size |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:20 JST） |
| Flag | `⟦answer:alpacahack-daily/what-is-my-size.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | heap, overflow, malloc_usable_size, chunk-size |
| 問題URL | https://alpacahack.com/daily/challenges/what-is-my-size |
| METIS run | `2496ee0600a741e4830106501c487849` |

## 概要

gets(buf_1) による heap overflow で隣接する buf_2 の chunk size を書き換え、malloc_usable_size(buf_2)==0x100 を満たして win() で shell を取る。

## 解析

malloc_usable_size は chunk header の size をそのまま信頼し、inuse 判定のため chunk 末尾の次 chunk の PREV_INUSE ビットも参照する。buf_1 は無制限の gets で溢れ、直後の buf_2 の size フィールドを上書きできる。

## 解法

payload = b'A'*0x18 + p64(0x109) + b'B'*0xE0 + p64(0x21)。size を 0x109 (chunksize 0x108, usable 0x100) にし、buf_2 chunk+0x108 に偽の次 chunk size (PREV_INUSE 付き) を置いて inuse 判定を通す。congrats 後 win() の shell で cat /flag.txt。

## 使用したスクリプト

- [what-is-my-size-solver.py](files/what-is-my-s/what-is-my-size-solver.py)

## 学び・再利用できる手法

- malloc_usable_size は header の size を信頼する
- inuse 判定には次 chunk の PREV_INUSE も必要

- **隣接 chunk の size 偽造で malloc_usable_size を操作**（pwn）: オーバーフローで次 chunk の size を書き換え、usable size を任意値にする。次 chunk 位置にも偽 size (PREV_INUSE) を置く。
  - 適用条件: 隣接 chunk へ届く heap overflow、usable size を検査する分岐

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:20 JST
- 使用アクション数: 11（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:20 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,957 | `f4c8853f9e6034394cab9958aff1ad99298f48a8af883f4c876402a3c64c91b4` |
| 01-00-what-is-my-size.tar.gz | 3,821 | `9896ce6f70db3582bc7be198b92c6a34d334b40de7f4ede933e2c553e69a2859` |
| .metis-derived/61ca0009dcc54e17bd9f54bdb6fdee42.bin | 30,720 | `eb50ed723d5d02efeec2adef89b5d6d1264dd3c41896b41ca8e10e6887ae36ed` |
| .metis-derived/b76b57438e7f4bfb88beb6076bd2f00b.bin | 16,400 | `d6b8986ff5b84848660af3b6ffd2e64f5b52428a254c37cb3811a7a2defb59b3` |
| .metis-remote/9df510658a4e45f584f46b2c39ecc32b.recv | 90 | `7f3d5d9628f0d3338cd9e79f114ee05b7d9dcef1fd9f657c8c97e70683bba5dc` |

### 接続先

- 34.170.146.252:37527

<sub>METIS writeup — 更新: 2026-11-24 12:20 JST</sub>
