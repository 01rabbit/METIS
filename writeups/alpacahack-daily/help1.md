# help1

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | help1 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:01 JST） |
| Flag | `⟦answer:alpacahack-daily/help1.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, pydoc, env, webbrowser, jail |
| 問題URL | https://alpacahack.com/daily/challenges/help1 |
| METIS run | `56356ecfb927490583b70a33ec82bbfb` |

## 概要

KEY=VALUE で環境変数を1つ設定した後に help() へ任意の文字列を渡せる。BROWSER に任意コマンドを入れ、help('antigravity') でモジュールを import させると webbrowser.open() が BROWSER のコマンドを実行し、/flag.txt を読める。

## 解析

help1.py は `key, value = input().split('=',1); os.environ[key]=value; help(input('help> '))` だけのプログラム。help() に名前を渡すと pydoc がそのモジュールを import する。標準ライブラリの antigravity は import 時に webbrowser.open() を呼ぶ。webbrowser は環境変数 BROWSER を読み、その値をコマンドとして実行する。値に %s があれば URL に置き換わる。

## 解法

1. `KEY=VALUE: ` に `BROWSER=sh -c 'cat /flag.txt' %s` を送る
2. `help> ` に `antigravity` を送る
3. webbrowser が `sh -c 'cat /flag.txt' <URL>` を実行し、フラグが出力される

METIS では `metis remote exchange RUN latest --script help1-exchange.json` で送信した。

## 使用したスクリプト

- [help1-exchange.json](files/help1/help1-exchange.json)

## 学び・再利用できる手法

- help()/pydoc は渡した名前のモジュールを import するため、import 時に副作用を持つモジュールを起点にできる
- 環境変数を1つ操作できるだけで、BROWSER・PAGER などコマンドとして解釈される変数経由で任意コマンド実行になりうる

- **BROWSER 環境変数による webbrowser 経由のコマンド実行**（misc）: Python の webbrowser モジュールは環境変数 BROWSER の値をコマンドとして実行する（%s は URL に置換）。環境変数を設定でき、webbrowser.open() を呼ばせる手段があれば任意コマンドを実行できる。
  - 適用条件: 対象プロセスの環境変数を1つ設定でき、webbrowser.open を呼ぶ処理（antigravity の import など）を起こせる
- **help()/pydoc に import 副作用のあるモジュールを渡す**（misc）: help('name') は pydoc がそのモジュールを import するため、import 時に処理を実行するモジュール（antigravity、this など）を渡すと副作用を起こせる。
  - 適用条件: help() の引数を入力で制御できる Python サービス

## METISの記録

- 期間: 2026-11-23 08:58 JST 〜 2026-11-23 09:01 JST
- 使用アクション数: 11（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_exchange ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:01 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 379,645 | `487ab9811f79066ee5e0f4ab154725c798cb2026241827c14aab4b6337fec8c7` |
| 01-00-help1.tar.gz | 589 | `2cbae050bd76eb617161546d5af2e1731a1bd9e4e0df5b9e24adfc64af7a133e` |
| .metis-derived/06fa765b463a43139bf843fe92ff89fb.bin | 10,240 | `b82de24ceffcaade4f488accedfc2dfee576b03beaf6db52d0a58d35e78161a6` |
| .metis-remote/3f4aea6706f4481da7ec85fc6bc15951.recv | 371 | `6e433cc1df002f1585cb4044aea3030c55044ce0e564893e2f18433c4b5903f9` |
| .metis-remote/4302effd54aa42b6bdf4acadf8053af8.json | 1,000 | `fcd85ecf9247517b57243ee1b6d69e2d2d1c8df711e0728d30a7d17e1e140120` |

### 接続先

- 34.170.146.252:58942

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
