# vanished

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | vanished |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/vanished.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | procfs, memory-forensics, python-heap |
| 問題URL | https://alpacahack.com/daily-bside/challenges/vanished |
| METIS run | `75086ad8995e43a1ae2fed67472c12d8` |

## 概要

秘密鍵を読み込んだ後に rm * でファイルを消し、シェルを渡す。鍵は Python プロセスのヒープに 32 バイトの bytes として残っている。

## 解法

y で削除させてからシェルで python3 を動かし、親の chal.py プロセスの /proc/PID/mem を走査して 32 バイトの bytes オブジェクトの候補を集めた。高エントロピーの候補を ⟦answer:alpacahack-b-side/vanished.md:solution#1⟧ として提出した。

## 使用したスクリプト

- [solver.py](files/vanished/solver.py)

## 学び・再利用できる手法

候補が複数出る。ゼロバイトを含まず乱数らしいものを優先する。

- **削除済みファイルの内容を実行中プロセスのメモリから回収する**（misc）: ファイルを消しても、読み込んだプロセスのメモリには値が残る。同じユーザーなら /proc/PID/maps と /proc/PID/mem でヒープを読み、オブジェクトの形（長さなど）で候補を絞れる。
  - 適用条件: 秘密を読み込んだプロセスが生きたまま、同じユーザーのシェルが得られる

## 参考

- https://alpacahack.com/daily-bside/challenges/vanished

## METISの記録

- 期間: 2026-11-29 08:36 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,764 | `42626e850674ee00cd23c31d35b3900470bb052dac31217aa03b0d00153f29bf` |
| 01-00-vanished.tar.gz | 828 | `00b5fcc50fa85ccc693a410ec0931b1d07f57f7e49d6fecec63be53924c98f22` |
| .metis-remote/dd2b5cb1a62949bba5cf404032c4a4fe.recv | 1,053 | `e9073851b95b09ddb83bc6d3ddcc4122272e9f3060ee6b5a063fc5525b2ea1e3` |

### 接続先

- 34.170.146.252:40520

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
