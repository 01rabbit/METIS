# toypqc

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | toypqc |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:24 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/toypqc.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto |
| 問題URL | https://alpacahack.com/daily/challenges/toypqc |
| METIS run | `ce987e58306e4ab49164699c3ee929ec` |

## 概要

n=7、m=10、誤差が {0,1} の小さな LWE（法 8380417）で、秘密ベクトルが flag の 3 バイトずつの塊になっている問題。

## 解法

A の q-ary 格子に目標ベクトルを埋め込み（埋め込み法による CVP）、LLL で誤差ベクトルを求めた。b-e から秘密を解き、全 10 行で A·s ≡ b−e を確かめ、3 バイトずつ ASCII に戻した。sage は使わず、Fraction の LLL を自作した。

## 使用したスクリプト

- [solve.py](files/toypqc/solve.py)

## 学び・再利用できる手法

- **誤差が小さい低次元 LWE は埋め込み法と LLL で解く**（crypto）: 誤差が 0/1 程度で次元が小さい LWE は、q-ary 格子に (b,1) を加えた埋め込み格子の最短ベクトルとして誤差が現れる。得た誤差で連立方程式を解き、全行の一致で確かめる。
  - 適用条件: LWE の行列 A と b が公開され、誤差が極端に小さく、次元が 10 前後

## METISの記録

- 期間: 2026-12-01 15:16 JST 〜 2026-12-01 15:24 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:24 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:21 JST | supported | LWE with n=7, m=10, binary error: q-ary lattice CVP with LLL recovers the error vector, then the secret by linear solve | Recovered error vector is binary and A*s=b-e holds mod p for all 10 rows; secret decodes to 21 printable bytes |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,264 | `efa7e4e47d162c856306d51767581dbef95043e071abc435357c785363ee19e4` |
| 01-00-toypqc.tar.gz | 1,358 | `710151dfea007f0dbdbe8b07330385927444729f232d1945441f04eb20ecd9a2` |
| .metis-added/solve.py | 1,294 | `ce278f70c8de414cb0f5fa326396828004df8767e10794c9bd2b0fc8024db630` |
| .metis-added/output.txt | 729 | `e74bc5af7c678295c4a439d6eea49b3fdacd15a99ec1594008539aececf58990` |
| .metis-added/tq_out.txt | 729 | `e74bc5af7c678295c4a439d6eea49b3fdacd15a99ec1594008539aececf58990` |
| .metis-added/tq_solve.py | 1,294 | `ce278f70c8de414cb0f5fa326396828004df8767e10794c9bd2b0fc8024db630` |

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
