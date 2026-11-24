# Flag for localhost

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | flag-for-localhost |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:06 JST） |
| Flag | `⟦answer:alpacahack-daily/flag-for-localhost.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, http, x-forwarded-for, express, nginx |
| 問題URL | https://alpacahack.com/daily/challenges/flag-for-localhost |
| METIS run | `2e9e5bde24f9475b83c047b05972a2fe` |

## 概要

Express が trust proxy=true の状態で req.ip を判定に使っており、nginx は X-Forwarded-For に追記するだけなので、クライアントが付けた偽の XFF 先頭値が req.ip になる。X-Forwarded-For: 127.0.0.1 を付けて / を取得するとフラグが返る。

## 解析

app.set('trust proxy', true) だと Express は X-Forwarded-For の最左要素を req.ip とする。nginx の $proxy_add_x_forwarded_for はクライアント送信の値を保持して後ろに追記するため、最左要素を攻撃者が制御できる。localhost 判定が破られる。

## 解法

GET / に 'X-Forwarded-For: 127.0.0.1' ヘッダを付けて送る。nginx 経由で XFF は '127.0.0.1, <client>' となり req.ip=127.0.0.1 となってフラグが返る。

## 使用したスクリプト

- [flag-for-localhost-solver.py](files/flag-for-loc/flag-for-localhost-solver.py)

## 学び・再利用できる手法

- trust proxy: true は XFF 偽装を許す。信頼ホップ数を指定すべき
- IP ベースのアクセス制御は XFF の扱いを確認する

- **X-Forwarded-For 偽装による IP 制限回避**（web）: リバースプロキシが XFF に追記するだけで、アプリが trust proxy 全信頼のとき、最左要素を偽装して送信元 IP 判定を突破する。
  - 適用条件: Express の trust proxy=true 等、XFF の最左値を信頼する構成。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:06 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:06 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,263 | `278583bef16c832859703963a67aff7c849b9776a84c1d149de55336532449a5` |
| 01-00-flag-for-localhost.tar.gz | 8,601 | `7c925d71f4cfc2e85f3fd918449f2bc46aac837dcc62485af7f36744ac04c861` |
| .metis-derived/6d64310874a0406fac6f0d1585cc32bd.bin | 40,960 | `2598a7104636dbee20bc0e5f55e62c9c7f714389570abf494dcbd9e8e7d90390` |

<sub>METIS writeup — 更新: 2026-11-24 12:07 JST</sub>
