# simple ROP?

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | simple-srop |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/simple-srop-simple-rop.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rop, pie, mid-function-jump |
| 問題URL | https://alpacahack.com/daily-bside/challenges/simple-srop |
| METIS run | `4ff02b1f3c4e432fab79a89b68b8dd1c` |

## 概要

gets のスタックオーバーフロー。SROP 用のガジェットが用意されているが、win の途中（引数検査の後）へ飛べば検査を飛ばせる。

## 解法

表示された win のアドレスから PIE の基点を求めた。戻り先を win+0x3e（lea rdi,[rsp+8]; execve）にし、その 16 バイト先に /bin/sh を置いた。オフセットは 72（main は sub rsp,0x48 で rbp を保存しない）。

## 使用したスクリプト

- [srop.py](files/simple-srop/srop.py)

## 学び・再利用できる手法

- **関数の途中へ飛んで引数検査を飛ばす**（pwn）: win(arg) が引数を検査してから execve するなら、検査の後の命令へ直接戻ればよい。参照されるスタックの位置に必要な値を置く。
  - 適用条件: 戻り先を書き換えられ、目的の処理の前に引数の検査がある

## 参考

- https://alpacahack.com/daily-bside/challenges/simple-srop

## METISの記録

- 期間: 2026-11-29 08:56 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,403 | `44c72ef47d911c250515aa3bcde004eed864294e64dfe4d2c2b498612257f737` |
| 01-00-simple-srop.tar.gz | 4,145 | `0ac7b3e1a733bbfbd58123c9bcde2e42377c093308875bb14f84d9b43f28db22` |
| .metis-remote/fff681ea5cc7454aa2580d0d7ddd60ab.recv | 120 | `d237bfa8a2e4fd921e24cbcd77b8779ac6b6954a76b30673c060b03906f02363` |

### 接続先

- 34.170.146.252:41304

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
