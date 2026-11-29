# memset note

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | memset-note |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/memset-note.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | stack-overflow, canary-leak, memset |
| 問題URL | https://alpacahack.com/daily-bside/challenges/memset-note |
| METIS run | `95e7a8d185e54634a2c93d2457e97414` |

## 概要

memset(buf, c, n) の n を自由に指定でき、スタック上の buf[100] から溢れる。1 バイトずつ書き戻してカナリアを保ったまま戻り先を win にする。

## 解法

105 バイト memset してカナリアの先頭の NUL を潰し、puts でカナリアを漏らした。その後、末尾側（127 から 104）へ順に 1 バイトずつ memset して戻り先を win（0x4011f6）、カナリアを元の値にした。size 0 でループを抜けてシェルを得た。フラグは作業ディレクトリの flag.txt にあった。

## 使用したスクリプト

- [solve.py](files/memset-note/solve.py)

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **長さを指定できる memset で 1 バイトずつスタックを組み立てる**（pwn）: memset は同じバイトしか書けないが、長さを 1 ずつ減らしながら末尾から書けば任意のバイト列になる。カナリアの NUL を潰して puts すれば先にカナリアを漏らせる。
  - 適用条件: memset の長さと値を利用者が決められ、バッファの内容を表示できる

## 参考

- https://alpacahack.com/daily-bside/challenges/memset-note

## METISの記録

- 期間: 2026-11-29 08:50 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×3, sandboxed_dynamic_execution ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,261 | `0b14610756219d895849589b10fe0ee00ef5c1cb2bdeef281c3cb4293643d0f3` |
| 01-00-memset-note.tar.gz | 3,183 | `7d4cd9c72c2446dd9eb42860a749cb6e010ec90f61a5a69c6e9c05be7bb0dfb9` |
| .metis-remote/6c184f53c4c440fda7c255d76403f235.recv | 1,890 | `a19cca553017da9f49e2a476a2267e37ed589f3e18a456fc5490cb4299d72307` |
| .metis-remote/8053334f7ba640eda73b7301827fa9f4.recv | 1,464 | `5ce0865adfaafa6e2c6ce1fca05e55d495e45b2c2286f2e87f7418441b22c80f` |
| .metis-remote/12184cc9f6e54b2080d5048ccc2f9718.recv | 1,994 | `341ea1d2c306efcd7ecce52a5b5b18dbc9cbd5cd9b3ce8efbcd7fa8781606903` |

### 接続先

- 34.170.146.252:18313

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
