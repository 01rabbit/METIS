# One More Approval

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | one-more-approval |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/one-more-approval.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | ECDSA, malleability, P-256 |
| 問題URL | https://alpacahack.com/daily/challenges/one-more-approval |
| METIS run | `21a418e6ce774a35a9afc27934135117` |

## 概要

ECDSA署名の可鍛性(malleability)を突く問題。サーバは既出署名のバイト列だけを拒否するため、(r,s)を(r,n-s)に変えた別バイト列でも検証を通る。

## 解析

used集合は署名のバイト列そのものを比較しているだけ。ECDSAでは(r,s)と(r,n-s)が同一メッセージに対して両方有効なので、署名を正規化(low-s等)しない検証では別署名として通る。

## 解法

サーバが出力する128桁hexの署名をr||sに分割し、s' = n - s (n はP-256の位数 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551)を計算してr||s'を送る。s'!=sなのでusedに含まれず、検証は成功してFLAGが出る。

## 使用したスクリプト

- [one-more-approval-solver.py](files/one-more-app/one-more-approval-solver.py)

## 学び・再利用できる手法

- 署名の再利用防止はバイト列ではなく署名対象/nonceで管理する
- ECDSAは(r,-s)で可鍛、low-s強制が必要

- **ECDSA signature malleability (r, n-s)**（crypto）: 既存の有効署名(r,s)から(r,n-s)を作ると同じ鍵・メッセージで有効な別署名になる。
  - 適用条件: 検証側がlow-s正規化をせず、署名のバイト列一致で再利用を判定している。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,983 | `10b1dec3a0635081166995e4f8dd3dc8536688ea04e986521ba0b8adec2a5b1e` |
| 01-00-server.py | 570 | `4afa9776202fd33148393a00b92eff3cd6c6090c686c140b109478a9f5b87e24` |
| .metis-remote/6ed971404a0e4e12a363e7903e4a4ce1.recv | 185 | `09fb354a6826b322c388885501b3b973c730280cb58dfb58f8060cfd7f7ea431` |

### 接続先

- 34.170.146.252:19710

<sub>METIS writeup — 更新: 2026-11-24 00:43 JST</sub>
