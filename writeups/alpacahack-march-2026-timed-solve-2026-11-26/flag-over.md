# flag-over

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | flag-over |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:29 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/flag-over.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, linux, procfs, environment |
| 問題URL | https://alpacahack.com/daily/challenges/flag-over |
| METIS run | `7cc25defc2aa4095ba0c8e95f26796cf` |

## 概要

server.py は子の bash -i にだけ FLAG を上書きした環境を渡す。親の python プロセスの環境には本物の FLAG が残っているので、bash から /proc/$PPID/environ を読んで flag を得た。

## 解析

server.py は os.getenv('FLAG') が flag 形式で始まることを確かめてから、env={'FLAG': アルパカの絵文字} を指定して subprocess.run(['bash','-i']) を実行する。上書きされるのは子プロセスの環境だけで、親の python server.py の初期環境（/proc/<pid>/environ）には本物の FLAG が残る。Dockerfile では USER nobody:nogroup なので bash と python は同じ uid で動き、python は dumpable なので、親の environ を読む権限チェックも通る。

## 解法

対話シェルに送るコマンドとして tr "\0" "\n" < /proc/$PPID/environ | grep FLAG と、予備の grep -a FLAG /proc/*/environ の2行を flag-over.in に書いた。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。1行目で親プロセスの FLAG が表示された。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [flag-over.in](files/flag-over/flag-over.in)
- [sendfile.py](files/flag-over/sendfile.py)

## 学び・再利用できる手法

子プロセスに渡す環境変数を上書きしても、親の環境からは消えない。同じ uid で動く親プロセスの秘密は /proc/<pid>/environ から読める。

- **親プロセスの /proc/<pid>/environ から上書き前の環境変数を読む**（misc）: 子プロセスにだけ別の環境を渡しても、親の初期環境は /proc/<親pid>/environ に残る。シェルからは $PPID で親を指定して NUL 区切りを改行に直して読む。
  - 適用条件: シェルを与えられ、親プロセスと同じ uid で動いていて、親が dumpable な（ptrace 読み取り権限チェックを通る）場合。

## 参考

- https://alpacahack.com/daily/challenges/flag-over

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:29 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,257 | `42d7eec111be526d97aba784d5af22aa760ccfd3e367c4a9cb48afb327cc5173` |
| 01-00-flag-over.tar.gz | 580 | `a6aba70faffb4fbec251014e9efa09b7e7f8bf99666b27c0963eaa56a303913b` |
| .metis-remote/1a6a656b9c0f4c3e8923123ac0182223.recv | 1,491 | `a498897605e090b6446d68471bcf0c3754aa872cf03bc9bb76e0bdd6e2af16c6` |

### 接続先

- 34.170.146.252:21064

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
