# permission denied 3

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | permission-denied-3 |
| カテゴリ | misc |
| 配点 | 5.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:37 JST） |
| Flag | `⟦answer:alpacahack-daily/permission-denied-3.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | linux, procfs, deleted-file, bash, fd-leak |
| 問題URL | https://alpacahack.com/daily/challenges/permission-denied-3 |
| METIS run | `3b2617e3bb6c4afd84f718bec21f2345` |

## 概要

スクリプトが flag を `install -m 400` でファイルに書いたあと `rm *` で全削除し、root の sh を渡す。flag はスクリプト本体に直書きされている。bash は実行中のスクリプトを fd で開いたままにするため、/proc/<pid>/fd から削除済みの chal.sh を読むと flag が得られる。

## 解析

chal.sh は `echo FLAG | install -m 400 /dev/stdin flag.txt; rm *; sh`。socat が `bash chal.sh` を実行し、bash は chal.sh を読み進めるために fd を開いたままにしている。`rm *` は unlink するだけなので inode は残る。プロセスは root で動くため、/proc/*/fd/* の中で readlink が `chal.sh (deleted)` を指す fd を cat すれば、flag を含むスクリプト本文が読める。

## 解法

1. 得られた sh で /proc 全体の fd を走査し、chal.sh を指すものを読む。
```sh
for p in /proc/[0-9]*; do for f in $p/fd/*; do case "$(readlink "$f" 2>/dev/null)" in *chal.sh*) cat "$f";; esac; done; done
```
2. 出力から `Alpaca{...}` を正規表現で抜き出す (solver は stdin/stdout でこのコマンドを送り、結果を解析する)。

## 使用したスクリプト

- [permission-denied-3-solver.py](files/permission-d/permission-denied-3-solver.py)

## 学び・再利用できる手法

- 削除されたファイルでも、どこかのプロセスが開いていれば /proc/<pid>/fd から読める。
- bash はスクリプトファイルを逐次読みするので、実行中スクリプト自身が fd として残る。

- **/proc/<pid>/fd から削除済みファイルを復元する**（misc）: unlink されたファイルも、開いている fd があれば /proc/<pid>/fd/<n> 経由で読める。readlink の結果が `(deleted)` を含む fd を探して cat する。bash が実行中スクリプトを開いたまま保持する性質と組み合わせると、削除されたスクリプト本体を回収できる。
  - 適用条件: 対象プロセスの /proc/<pid>/fd を読める権限 (同一ユーザーか root) があり、秘密を含むファイルを誰かがまだ開いていること。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:37 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:37 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,224 | `96a41e77f02c1a4b9e9b8e5a118b650a32d7dc1de9698bfd8ede283824afe095` |
| 01-00-permission-denied-3.tar.gz | 523 | `80bbee701d0af7e47aad8303207032de1356d9ad444ee369c1c65a5ccaf50180` |
| .metis-derived/541dbba6428148629b5de4cbe2130751.bin | 10,240 | `edd953722816c6dcb79539ea0fbfedb05164f5d7765f590c8828ccd3b2ff07b6` |
| .metis-remote/11c927a8ff7249f0b9f13b657b5d093f.recv | 109 | `c1481e0d4489eb7c41afd1c3067f0968de2850b2bfda78bab0d64ff7a41b1424` |

### 接続先

- 34.170.146.252:14117

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
