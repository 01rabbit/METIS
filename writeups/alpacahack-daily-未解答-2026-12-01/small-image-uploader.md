# small-image-uploader

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | small-image-uploader |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 16:01 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/small-image-uploader.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/small-image-uploader |
| METIS run | `8628a323ff5241a88eccd65bff2cb615` |

## 概要

1KB までの画像をアップロードできる問題。/file の file_id が検査なしで fetch(`/api/filename/${fileId}`) に入り、応答が innerHTML に入る。

## 解法

file_id=../file/<UUID> とすると fetch が /api/file/<UUID> に正規化され、アップロードした内容がそのまま innerHTML に入る。<img onerror> を書いた .png をアップロードし、そのページを bot に報告して 外部受信先（webhook.site、マスター指定）で flag を得た。続編（-2）の MIME の手口はこちらでは使えなかった。

## 学び・再利用できる手法

- **fetch の URL に入る ID で ../ を使い別の API の応答を取り込ませる**（web）: クライアント側で fetch(`/api/x/${id}`) の結果を innerHTML に入れている場合、id に ../ を含めると別の API（アップロード内容をそのまま返すものなど）の応答を取り込ませられる。
  - 適用条件: クエリの ID が検査なしで fetch の URL に入り、応答が innerHTML に入る

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 16:01 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 16:01 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 397,507 | `9045f6ef76f68c00d154d87190c048ed413092f8cacf891a29335c25ab4eb2e4` |
| 01-00-small-image-uploader.tar.gz | 27,281 | `fbf001aa84ff04521a8934f62b97771f35e8d4e75bf5b9e915caebe454785f17` |
| .metis-remote/445e54e061f14513a5b6022796c143cd.recv | 231 | `bce4648354751b45f6530536c04dd582741971603e72847c32cf8110e83dfada` |
| .metis-remote/a832e5760c734b0ea5df047e2555b6da.recv | 279 | `d11bb6b181accb5e0ecc48dccb49b65b79c8541e7d8dc126faebae7668ac4a31` |

### 接続先

- 34.170.146.252:10125
- 34.170.146.252:14270

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
