# Git Note

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | git-note |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/git-note.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | git, filter, config-injection |
| 問題URL | https://alpacahack.com/daily-bside/challenges/git-note |
| METIS run | `3a71f1659ada4ea1b6250b2855f98dfb` |

## 概要

ノートを git で管理するアプリ。.git/config を書けるので clean フィルタでフラグを blob に取り込み、undo で作業ツリーに戻して読む。

## 解析

safe_join はノートディレクトリの外を禁じるが、その中の .git は書ける。add のたびに git add と commit が走る。

## 解法

(1) .git/config に clean = cat /flag-*.txt のフィルタを書き、(2) .gitattributes で loot に適用し、(3) loot を追加してフラグ入りの blob をコミットさせた。(4) フィルタを cat に戻し、(5) loot を上書きしてコミットし、(6) undo（reset --hard HEAD~1）で 1 つ前の blob を作業ツリーに戻して show した。

## 使用したスクリプト

- [gitnote.py](files/git-note/gitnote.py)

## 学び・再利用できる手法

- **書き込める .git/config の clean フィルタでファイルを blob に取り込む**（misc）: clean フィルタはステージング時に任意のコマンドを実行し、その出力を blob にする。reset や checkout で作業ツリーに戻せば中身を読める。
  - 適用条件: リポジトリ内の任意のパス（.git を含む）に書けて、アプリが git add/commit/reset を実行する

## 参考

- https://alpacahack.com/daily-bside/challenges/git-note

## METISの記録

- 期間: 2026-11-29 08:27 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,554 | `437cb34ba8acda277dead7303c8abb425b14d5039820a143397d0e60e72d9fcf` |
| 01-00-git-note.tar.gz | 1,239 | `e3b8871e10d8256874a5c933e8c6f73be48dab53d9f800666ede302ee145e638` |
| .metis-remote/c8cc7d2d89dd4d2182311fb53a90cb19.recv | 1,320 | `780fd14c4dcf3759004b42a991093b4b0c014dc2f9e5740719a1fcb282a4afe5` |

### 接続先

- 34.170.146.252:48717

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
