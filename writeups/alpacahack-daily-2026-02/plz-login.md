# Plz Login

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | plz-login |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:17 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/plz-login.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | flask, debug-mode |
| 問題URL | https://alpacahack.com/daily/challenges/plz-login |
| METIS run | `22d55a15ff694cb2b0a01ca17b103533` |

## 概要

Flask が debug=True で動いており、空のユーザー名で IndexError を起こすと Werkzeug のデバッガが比較行を含むソースを表示する。

## 解法

username を空にして POST /login し、トレースバックに出た password != "..." からパスワードを読み、admin でログインした。

## 学び・再利用できる手法

- **Flask のデバッグモードで例外を起こしてソースの秘密を読む**（web）: debug=True の 500 ページはトレースバックに周辺のソース行を表示し、ハードコードされた秘密が見える。
  - 適用条件: app.run(debug=True) で、入力から例外を起こせる

## 参考

- https://alpacahack.com/daily/challenges/plz-login

## METISの記録

- 期間: 2026-11-29 00:48 JST 〜 2026-11-29 01:17 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:17 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,490 | `ba450ecf084b1a0316456620184eb6b02f5bc30295a781fe9e4c275a499f52bd` |
| 01-00-plz-login.tar.gz | 1,780 | `a6a75f28078963703bd0f06aaef1dd3dff2db149e513144125ba626aff6ecd96` |
| .metis-web/4a44d49176834077828ad3112e78098e.bin | 14,029 | `e207718db1c6f53958ad3e1d68d108ee32960d636b8c46196fea05f532ec2ddc` |
| .metis-web/bd016d0ee47b4df9af1884244ffd4325.bin | 307 | `7f8a9190cb45b149ed97d09d51e29492e23a6f88cc9ab99e8b3e604637150c59` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
