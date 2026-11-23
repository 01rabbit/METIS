# fake-shuffle-proof

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | fake-shuffle-proof |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:27 JST） |
| Flag | `⟦answer:alpacahack-daily/fake-shuffle-proof.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | commitment, hash, logic |
| 問題URL | https://alpacahack.com/daily/challenges/fake-shuffle-proof |
| METIS run | `4ed00471d8ae47ddb2ac99b3fa0cd74d` |

## 概要

commitment がランク(A/K)のみをハッシュし色を含まないため、異色ペアの proof を同色ペアの verify に流用できる。

## 解析

rank_only_commit は (rank小,rank大,KEY) のみをハッシュ。issue は異色ペアのみ許可だが、verify は同色ペアなら flag を返す。(0,3) と (0,2) は rank が共に (0,1) で同一 hash になる。

## 解法

issue で left=0,right=3 の proof を取得し、verify で left=0,right=2 にその proof を提示する。同色なので flag が出る。

## 使用したスクリプト

- [fake-shuffle-proof-solver.py](files/fake-shuffle/fake-shuffle-proof-solver.py)

## 学び・再利用できる手法

- commitment は検証で使う全属性(色など)を含める
- issue と verify で入力制約が非対称だと流用攻撃が成立する

- **Commitment collision via omitted field**（crypto）: ハッシュ対象から属性が欠落している場合、別入力に対し同じ proof を再利用する。
  - 適用条件: issue 側の入力制約が verify 側より厳しく、欠落属性が制約対象

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:27 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,797 | `7f6abfc33f51745eea01edbd7eab7978cac55fb97e392f244823d3dd70d0af50` |
| 01-00-server.py | 1,903 | `a5afb1c3bc4eb232c312977beb8699c473aaa2f33610f5ef3bf44bdd2d879f62` |
| .metis-remote/b5e376d2d566474cad1c4f08f702667b.recv | 366 | `fb9fe8bcd9e6f36fc234ba7e3c7d1b218d2efc0756a355688af3d11c34d48cd9` |

### 接続先

- 34.170.146.252:36706

<sub>METIS writeup — 更新: 2026-11-23 20:27 JST</sub>
