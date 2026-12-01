# babybypass

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | babybypass |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:41 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/babybypass.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/babybypass |
| METIS run | `f1761782f57248829866cfd1d0d2d796` |

## 概要

Node.js のログインで、入力から引用符を replace("'", "") で除いてから SQL に埋め込む問題（TSG LIVE! 17 の過去問）。

## 解法

文字列を引数にした replace は最初の 1 個しか置き換えない。username に '' を送ると ' が 1 つ残り、SQLite の '' のエスケープと組み合わさって password 部分が生の SQL になる。password に ' OR rowid=1--' を送り、最初に登録された admin の行を返させた。

## 使用したスクリプト

- [post.py](files/babybypass/post.py)

## 学び・再利用できる手法

- **JavaScript の replace(文字列) は最初の 1 個しか置き換えない**（web）: String.prototype.replace に文字列を渡すと最初の一致だけが置き換わる。引用符の除去をこれで行っていると、引用符を 2 つ送れば 1 つ残り、SQL インジェクションになる。
  - 適用条件: 入力の無害化に replace("'", "") のような文字列置換を使い、結果を SQL 文字列に連結している

## METISの記録

- 期間: 2026-12-01 15:14 JST 〜 2026-12-01 15:41 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:41 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:36 JST | supported | JS String.replace with string pattern removes only first quote; SQL injection login bypass | app.js read; two quotes in username leave one quote that closes the literal, so the second field becomes raw SQL |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,482 | `6a4171d72dac273bd1a0abe04f306a26bb4d29e52ffd0a5b7bedda32fe99cb58` |
| 01-00-babybypass.tar.gz | 16,340 | `b88996806aeaf70b61d0c178ad0e99b3e9bb9b895475a98635d2ba1fd5e4952f` |
| .metis-remote/b71d86f9a6254ed2af86f65204e0d79e.recv | 269 | `790dfb67f34026c5b8f216f62b5dc96b20198058b4220e11fc09345710a5159c` |

### 接続先

- 34.170.146.252:54972

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
