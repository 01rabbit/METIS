# Only one

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | only-one |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:02 JST） |
| Flag | `⟦answer:alpacahack-daily/only-one.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | command, subprocess, restricted-input |
| 問題URL | https://alpacahack.com/daily/challenges/only-one |
| METIS run | `0ad1921ac024487ebd02dbbf8f3560f6` |

## 概要

入力の先頭1文字だけをコマンド名として subprocess.run([c]) で実行し、終了コードが0ならフラグを表示する。1文字で存在し、引数なしで成功するコマンド `w` を送って解いた。

## 解析

chal.py は `command = input('$ ')[:1]; subprocess.run([command]).check_returncode(); print(FLAG)`。シェルを通さないので、PATH 上にある1文字の実行ファイルで、引数なしでも終了コード0を返すものが必要。Debian 系イメージには procps の `w`（ログインユーザーと負荷の表示）があり、引数なしでも正常終了する。

## 解法

1. `$ ` に `w` を送る
2. `w` が uptime とユーザー一覧を表示して終了コード0で終わる
3. 続けてフラグが表示される

METIS では `metis remote exchange RUN latest --script only-one-exchange.json` で送信した。

## 使用したスクリプト

- [only-one-exchange.json](files/only-one/only-one-exchange.json)

## 学び・再利用できる手法

- 文字数制限のあるコマンド実行では、まず対象イメージの PATH にある短い名前のコマンドを列挙する
- 1文字のコマンドとしては `w`（procps）や `[`（coreutils、引数なしでは失敗）がある

- **1文字コマンド名で正常終了する実行ファイルを探す**（misc）: 入力長が極端に制限され、引数なしでコマンドを実行して終了コードだけを見るサービスでは、PATH 上の短い実行ファイル名（procps の w など）を列挙し、引数なしで0を返すものを選ぶ。
  - 適用条件: シェルを通さず、入力をそのままコマンド名として実行し、成功判定だけを行う

## METISの記録

- 期間: 2026-11-23 08:58 JST 〜 2026-11-23 09:02 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_exchange ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:02 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,448 | `c8547c582799bad22d8844f3a67de53eab66566195ba250f23bb2e27c51b3461` |
| 01-00-only-one.tar.gz | 662 | `6aa43ccf8cec0c03bdb1ef7ea5e2955453e48d4b23f102f0e0eb8efae36ef9e2` |
| .metis-derived/79e03a276d484725abd42ccbb89db4ea.bin | 10,240 | `d7aa63cb8ec0906bbd9934101649f9435cf61a0b8d2a451ec5a6d539e132456f` |
| .metis-remote/32d117c9fb714cadb68ea64ea42472a3.recv | 188 | `7f97864e86778b76693f010929cd3aa124f1bd053220d095d077460a42b9348b` |
| .metis-remote/0f4aaca537454de69a2e648e9cae3765.json | 492 | `517d3c1d983e19d1157130a3077113bc3479c20ce3045d61c839d2a0af769635` |

### 接続先

- 34.170.146.252:22676

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
