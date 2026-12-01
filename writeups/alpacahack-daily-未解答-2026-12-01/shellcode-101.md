# shellcode-101

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | shellcode-101 |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:23 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/shellcode-101.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn |
| 問題URL | https://alpacahack.com/daily/challenges/shellcode-101 |
| METIS run | `63245e4fedc94816923a54de10e18340` |

## 概要

0x100 バイトの RWX 領域に fgets で読み込んだ内容をそのまま実行する問題。フィルタも seccomp もない。

## 解法

改行（0x0a）を含まない 23 バイトの execve("/bin/sh") シェルコードを送り、続けて cat /flag.txt を送った。sandbox の qemu-x86_64 で偽の flag を使って動作を確かめてから、本番に流した。

## 使用したスクリプト

- [solve.py](files/shellcode-10/solve.py)

## 学び・再利用できる手法

- **fgets で読むシェルコードは改行バイトだけを避ける**（pwn）: fgets は改行で読み込みを止めるので、シェルコードに 0x0a を含めない。NUL は問題にならない。短い execve(/bin/sh) を送り、その後のコマンドで flag を読む。
  - 適用条件: RWX 領域に fgets で入力を読み、そのまま呼び出している

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:23 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:23 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:20 JST | supported | RWX mmap 0x100 fgets; plain execve shellcode, no newline bytes | chal.c: mmap RWX, fgets, call |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,240 | `5c08daa291e21a224e43672f180c2190bf3ac7699a5f0aafb99c35dedb377457` |
| 01-00-shellcode-101.tar.gz | 3,598 | `3b6d2398a5fea60320b16541d2287b770c8b717d3df7ed56922b10e567527c75` |
| .metis-added/chal | 16,200 | `cd85c0060c06255728210488cf68f69ea37c722331d8a10fea8c3accc1ab2962` |
| .metis-remote/80cbee9fb925458b8ec155bb79c16a4e.recv | 149 | `72978bcec2870f0db84b4140434d69d8a46cccecb03a2f8f447bea3f234a760c` |

### 接続先

- 34.170.146.252:35254

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
