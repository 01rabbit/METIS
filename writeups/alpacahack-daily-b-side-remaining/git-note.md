# Git Note

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | git-note |
| カテゴリ | Misc |
| 配点 | 1 |
| 状態 | 調査中 |
| Flag | - |
| タグ | misc, git, clean-filter, path-validation |
| 問題URL | https://alpacahack.com/daily-bside/challenges/git-note |
| METIS run | `ddfa577918d34a9d816eb357ed6e98ad` |

## 概要

Git内部設定へノートとして書き込み、clean filterでコンテナ内の秘密ファイルをblob化してundoで復元する。サインイン済みブラウザでのインスタンス起動と提出が未実施のためhandoff。

## 解析

chal.pyのsafe_joinはnotes配下のみを条件にするため、.git/configへのwrite_textを許す。add_noteはその後git addとcommitを実行する。Dockerfileは秘密ファイルをルート直下のflag-<md5>.txtへ移す。Git filterのclean commandはシェルで実行されるので、/flag-*.txtをglobで読める。undoはgit reset --hard HEAD~1である。隔離サンドボックスで配布物の展開までは確認したが、サンドボックスイメージにgitがなく動的再現は環境要因で未完了。

## 解法

ブラウザでサーバを起動後、次を順番に入力する。各addのcontent末尾は単独行EOF。 (1) a、name=.git/config、content=[user]改行 email = nobody@example.com 改行 name = nobody 改行 [filter "pwn"] 改行 clean = cat /flag-*.txt 改行 smudge = cat。git addは失敗しても設定の上書きは残る。 (2) a、name=.gitattributes、content=loot filter=pwn。 (3) a、name=loot、content=dummy。これでcommit内のloot blobが秘密ファイルになる。 (4) a、name=.git/config、同じuser設定とfilter設定を入れるがclean = cat、smudge = catにする。 (5) a、name=loot、content=overwrite。これで新commitは通常内容、親commitは秘密blobとなる。 (6) uでundo、続けてs、name=loot。表示された候補を問題ページのSubmit欄へ一度だけ送る。詳細な入力ブロックは.metis-state/work/git-note-writeup.mdにも保存した。

## 使用したスクリプト

- [git-note-validate.py](files/git-note/git-note-validate.py)

## 学び・再利用できる手法

入力パスがリポジトリ内に制限されても.gitの除外がなければGit設定や属性が攻撃面になる。clean filterで外部ファイルをindex/blobへ取り込み、履歴操作で作業ツリーへ戻せる。


## METISの記録

- 期間: 2026-11-29 07:54 JST 〜 2026-11-29 07:55 JST
- 使用アクション数: 5（read_only_artifact_analysis ×4, sandboxed_dynamic_execution ×1）

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 07:56 JST | supported | Git metadata write enables clean-filter flag capture | chal.py permits .git/config writes; Dockerfile stores flag at /flag-<md5>.txt; add commits filtered blobs and undo performs reset --hard HEAD~1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,554 | `0ee623faaa8e29ebf1b5287827c0cbfee0deba025a97533c987d87deb3b6a92a` |
| 01-00-git-note.tar.gz | 1,239 | `e3b8871e10d8256874a5c933e8c6f73be48dab53d9f800666ede302ee145e638` |

<sub>METIS writeup — 更新: 2026-11-29 07:56 JST</sub>
