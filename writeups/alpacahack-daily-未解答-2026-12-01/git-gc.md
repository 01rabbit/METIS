# git-gc

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | git-gc |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:21 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/git-gc.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc |
| 問題URL | https://alpacahack.com/daily/challenges/git-gc |
| METIS run | `12e77ab2198d4593b4ea381c5eadfb5d` |

## 概要

配布された .git から、reset --hard HEAD~1 と git gc で消えたはずの flag コミットを復元する問題。reflog（logs/HEAD）に add flag のコミットが残っているため、gc 後もコミット・ツリー・blob が packfile に保持されていた。

## 解法

packfile と idx を自作の Python（zlib とデルタの展開）で読み、5 オブジェクトの中から flag.txt の blob を取り出した。配布リポジトリの config や hooks を実行しないよう、ホストでは git を使わなかった。

## 使用したスクリプト

- [readpack.py](files/git-gc/readpack.py)

## 学び・再利用できる手法

- **reflog が残ると gc 後も消したコミットが packfile に残る**（misc）: reset で消したコミットも reflog から到達可能なら git gc で削除されず、packfile に圧縮されて残る。packfile を直接読めば blob を取り出せる。
  - 適用条件: 配布された .git で履歴の書き換えと gc が行われ、logs/HEAD などの reflog が残っている

## METISの記録

- 期間: 2026-12-01 15:14 JST 〜 2026-12-01 15:21 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:21 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:20 JST | supported | Flag commit was reset away, but reflog still references the add-flag commit so gc kept its blob in the pack; parsed pack offline and read the flag blob | logs/HEAD lists add-flag commit 75a6ad9; pack has blob 4c820f24 containing the flag text |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 384,933 | `1481f1efe504c7b4af57967770bfc8efa0af335951a1e33c453408beba2fe56b` |
| 01-00-git-gc.tar.gz | 11,030 | `950d48b89d70f4165a2278578f7a6677db7aaa7d5049c6fc81b166d2b6851b38` |

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
