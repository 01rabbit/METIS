# Floating Equality

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | floating-equality |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:11 JST） |
| Flag | `⟦answer:alpacahack-daily/floating-equality.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | floating-point, rounding, misc, python, input-validation |
| 問題URL | https://alpacahack.com/daily/challenges/floating-equality |
| METIS run | `d6f6941e049542ee8acca128ff4de935` |

## 概要

入力文字列 s を float(s) と float(s + "e9") の 2 通りで 1e9 倍し、その差の絶対値が 1e-10 以上ならフラグを出すチェッカー。10 進文字列を 2 進浮動小数点へ変換する誤差を利用し、小数部を含む短い値で差が生じる入力を選ぶ。

## 解析

検証は float(s + "e9") と float(s) * 1e9 の差を EPS と比較する。float(s) * 1e9 は 2 段階の丸めを含むため、10 進数として正確な値と一致しない場合がある。例えば 4.1 は float("4.1e9") = 4100000000.0 になるが、4.1 * 1e9 は 4099999999.9999995 になり、差は約 4.77e-07 で閾値 1e-10 を超える。入力は正規表現と長さ制限で検証されるため、非負の小数表記で 16 文字以内に収める必要がある。

## 解法

1) 正規表現 (?:0|[1-9][0-9]*)\.[0-9]{1,9} に合う短い小数を選ぶ。2) ローカルで abs(float(s+"e9") - float(s)*1e9) >= 1e-10 を確認する。3) 候補 "4.1" を value> に送る。ソルバーはこの 1 行を送信し、返ってきた行のうち FLAG: を含む行を stderr に出す。

## 使用したスクリプト

- [floating-equality-solver.py](files/floating-equ/floating-equality-solver.py)

## 学び・再利用できる手法

- 浮動小数点の等価判定は、10 進の意味的な等しさと 2 進の丸め結果が一致しないことを前提に評価する。
- 差分を EPS で判定する問題では、閾値の向きと例外経路（assert と except の関係）を先に確認する。

- **10進リテラルと乗算結果の浮動小数点差分の利用**（misc）: float(s+"e9") と float(s)*1e9 は 2 進丸めの違いで一致しないことがあり、その差を条件に使えるチェッカーでは、差が閾値を超える短い入力を選ぶ。
  - 適用条件: 2 つの浮動小数点計算結果の差を EPS と比較し、差が閾値以上のときに秘密を出すチェッカーで、入力が正規表現と長さで制限されている場合。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:11 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:11 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,266 | `2e73fec53b43b0031cdfe68649dc2effbc590d5f0fe290b060f3344114df7093` |
| 01-00-floating-equality.tar.gz | 918 | `c59f5152e390c76cc9a8868f4b9ba4507dcefb682feb59796acf5d392ec2ce3d` |
| .metis-derived/bd9a89b2f3534755bddd2547a09efe33.bin | 10,240 | `21ace77503c491fa5c8267a61df87e262fea5cba978f4e82ea339fbcdc334345` |
| .metis-derived/61652f0e41184517a1ec18ee5436c356.bin | 526 | `9e3fc342c62ec589a15be629dde71189dd993d9d7560366d00c09e125a5e25b7` |
| .metis-remote/c0cdbcac71854ead97ef1ebabd09d7a2.recv | 168 | `56bdd75d94be453c5364994a819b7d64b5edc5387ca6ce50aa0dfa5d138e928c` |

### 接続先

- 34.170.146.252:38593

<sub>METIS writeup — 更新: 2026-11-24 12:11 JST</sub>
