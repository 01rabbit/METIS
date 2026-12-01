# bash-runner

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | bash-runner |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 16:02 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/bash-runner.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc |
| 問題URL | https://alpacahack.com/daily/challenges/bash-runner |
| METIS run | `27ed3f17dbd843ac8ea8c834fa156b9d` |

## 概要

入力したパスが既存のファイルなら bash <path> を実行する問題。METIS は独力では解けず、マスターの指示で出題期間終了後に公開された作問者の writeup を参照して解いた。

## 解法

bash は不正な行を飛ばして次の行を実行するので、シェルのパスが並ぶ /etc/shells を渡すと /bin/sh が起動する。その後に cat /flag* を送った。flag に空白が含まれる。ほかに /proc/self/comm（bash が読むと中身が bash になる）などの解法もある。

## 学び・再利用できる手法

- **bash に既存のテキストファイルを読ませてコマンドを起動する**（misc）: bash <ファイル> は失敗した行を飛ばして次の行を実行するので、シェルやインタプリタのパスを行として含むテキスト（/etc/shells、/proc/self/comm、dpkg の .list、man ページ）を渡せば任意コマンドの実行につながる。
  - 適用条件: 任意の既存ファイルのパスを bash に渡せるが、ファイルの作成はできない

## 参考

- https://github.com/minaminao/my-ctf-challenges/tree/main/ctfs/daily-alpacahack/20260123_bash-runner

## METISの記録

- 期間: 2026-12-01 15:14 JST 〜 2026-12-01 16:02 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 16:02 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:25 JST | proposed | server takes a path, checks os.path.isfile, then runs os.system(bash PATH); no upload primitive, only existing files reachable | jail.py: isfile(path) then os.system(f'bash {path}'); Dockerfile python:3.14.2, flag moved to /flag-<md5>.txt, /app holds only hello.sh and jail.py; sandbox probe: Python 3.13 image, no socat, no flag, only metachar-named files are non-target paths |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,636 | `804401453c741ff3f9ecebaf1eecb3ab8c87f9c54d3d044c5910cd99824b7e9c` |
| 01-00-bash-runner.tar.gz | 677 | `7597748b10591328096bd127008366fd13dbf88889bbd5e97540d063dc948f33` |
| .metis-added/s.sh | 245 | `a957ba9d6b3095c26459475126852b5ad94f39628bef139e9aeaf7160e46a761` |
| .metis-added/jail.py | 143 | `fd2278fc3b9dbe4f30a93aae2c065db96a76fe6604c7d55cda225136218ba726` |
| .metis-remote/1c9ce6da5a544c4cb15a021e25546f0b.recv | 107 | `187804b9541a92563cd860e5ff41f7e42a514df2b9233a2f759019bb13e7224e` |

### 接続先

- 34.170.146.252:15736

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
