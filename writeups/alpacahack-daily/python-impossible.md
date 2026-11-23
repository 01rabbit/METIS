# Python:Impossible

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | python-impossible |
| カテゴリ | misc |
| 配点 | 3.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:50 JST） |
| Flag | `⟦answer:alpacahack-daily/python-impossible.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, assert, PYTHONOPTIMIZE, env-injection |
| 問題URL | https://alpacahack.com/daily/challenges/python-impossible |
| METIS run | `900b13f56f884d9da2a2ff8f8fa8332e` |

## 概要

サーバーは利用者が指定した環境変数 1 個を加えて子プロセス chall.py を起動する。chall.py は `assert n > 0` と `assert n < 0` を両方満たさないと flag を出さないが、PYTHONOPTIMIZE=1 を渡すと assert が除去されるので、どの引数でも flag が表示される。

## 解析

server.py は `env> ` で NAME=VALUE を受けて最初の '=' で分割し、`arg> ` で引数を受け、`subprocess.run([python, chall.py, arg], env=os.environ | {name: value})` を実行する。chall.py の 2 つの assert は同時には成立しない。Python は環境変数 PYTHONOPTIMIZE が空でなければ -O と同じ扱いになり、assert 文をコンパイル時に除去する。

## 解法

1. `env> ` に `PYTHONOPTIMIZE=1`、`arg> ` に `1` を送る。
```python
read_until(b"env> "); sys.stdout.write("PYTHONOPTIMIZE=1\n")
read_until(b"arg> "); sys.stdout.write("1\n")
```
2. 子プロセスが出力した flag を受け取る。

## 使用したスクリプト

- [python-impossible-solver.py](files/python-impos/python-impossible-solver.py)

## 学び・再利用できる手法

- assert は検証手段にならない。-O / PYTHONOPTIMIZE で消える。
- 子プロセスに任意の環境変数を渡せるなら、PYTHON* 系変数でインタプリタの挙動を変えられる。

- **PYTHONOPTIMIZE で assert ベースの検査を無効化する**（misc）: Python の assert は -O または環境変数 PYTHONOPTIMIZE が空でないときに除去される。子 Python プロセスの環境変数を制御できる場合、PYTHONOPTIMIZE=1 を設定して assert による到達不能条件を素通りさせる。
  - 適用条件: 攻撃者が Python 子プロセスの環境変数を 1 つ以上設定でき、検査が assert 文で実装されていること。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:50 JST
- 使用アクション数: 13（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:50 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,486 | `beb70722644f4fe99e9795b5524b3cee7ad3f443727e1799c5bf785ea3bd8bf8` |
| 01-00-python-impossible.tar.gz | 793 | `b0f723c439e121acec8b112746e04b488f9bc14a34f84d43e447e49bfd3225ee` |
| .metis-derived/d04bea9bd3074beaabb4c5740dd918fd.bin | 10,240 | `3dcde7e7deeea1ee564a04c068c9e7828f7113d88eeb21c172059edfb7bc648f` |
| .metis-derived/aafd352e57b64b808689c722e1825af5.bin | 322 | `02ac3ab5e55056241ee97776bfbc4fa1be7e4b0b002148e63f84fcb7e884921a` |
| .metis-derived/7f87cce4bdc849d8b2f61c5100f4e93c.bin | 136 | `7ea18fe789d6bfa86c336a00a9707b1e1809d9350bf419a5642d92f61edfbfc5` |
| .metis-remote/7e724c3cb4e84a7783e36fd441eee5fe.recv | 52 | `2be50d6edcea6e5eca9e81380c023ef2498559013e3ed5363c9c6b9aed9cfe70` |

### 接続先

- 34.170.146.252:45588

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
