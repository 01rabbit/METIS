# Redirecting to Login Page

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | redirecting-to-login-page |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/redirecting-to-login-page.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | php, redirect, missing-exit, EAR |
| 問題URL | https://alpacahack.com/daily/challenges/redirecting-to-login-page |
| METIS run | `465fe80a387c41c493ceff48cddf9d22` |

## 概要

index.php が header('Location') の後に exit せずフラグを echo しており、302 レスポンスのボディにフラグが含まれる。リダイレクトを追わずに GET / するだけで取得できる。

## 解析

PHP の header("Location: ...") は実行を止めない。index.php は直後に FLAG を echo するため、302 のボディに出力される。ブラウザは Location に従うので見えないが、リダイレクトを追わないクライアントでは読める。

## 解法

GET / を送り、リダイレクトを追従せず(curl の -L なし / urllib で redirect を無効化)ボディを読む。Burp 等でも 302 のボディに Flag: ... が見える。

## 使用したスクリプト

- [redirecting-to-login-page-solver.py](files/redirecting-/redirecting-to-login-page-solver.py)

## 学び・再利用できる手法

- header(Location) の後は必ず exit する
- 302 のボディも情報漏洩経路になる

- **Execution After Redirect によるボディ漏洩**（web）: リダイレクト応答後も処理が続く実装では、302 のボディに秘匿情報が含まれる。リダイレクトを追従せず生レスポンスを確認する。
  - 適用条件: サーバが Location ヘッダ送出後に exit/die せず出力を続ける

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,364 | `f0b9fb689f6cb5954842116bd8424a996fd8ff821a49e50fdd64b88a68a2d7b9` |
| 01-00-redirecting-to-login-page.tar.gz | 1,182 | `91d33f9a4c5b186faecede7896d189edda3a9115cb74c9bec370c2bb67b02ca4` |
| .metis-derived/20b14498baa247feb9cac63d1adfe97e.bin | 10,240 | `34e6e92d51b42032b4179da68a9a23523047e19f21238e298eef410ebd36ac8b` |
| .metis-web/0a75c962ce044b8eb74ab7183dcf1777.bin | 37 | `ab97652c948f425e4755e16bc34662b7b522fb466e3667e0bf8d437485175b32` |

<sub>METIS writeup — 更新: 2026-11-24 00:43 JST</sub>
