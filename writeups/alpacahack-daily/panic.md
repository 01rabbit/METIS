# Panic

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | panic |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:10 JST） |
| Flag | `⟦answer:alpacahack-daily/panic.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | fastify, error-handler, node |
| 問題URL | https://alpacahack.com/daily/challenges/panic |
| METIS run | `c81a248488eb493ea6778070bef7f4d6` |

## 概要

Fastifyのリクエスト処理中にエラーが発生すると、setErrorHandlerが常にprocess.env.FLAGを返すため、不正なJSONボディを送るだけでフラグが得られる。

## 解析

全パスを受けるHTMLを返すだけのルートだが、setErrorHandlerが環境変数FLAGをそのまま返す。Fastifyは既定でapplication/jsonのパーサを持つため、Content-Type: application/jsonで壊れたJSONを送るとFST_ERR_CTP_INVALID_JSON_BODY等のエラーとなり、エラーハンドラ経由でフラグが応答される。

## 解法

POST / に Content-Type: application/json, body '{' を送る。返却値(文字列)がそのまま応答本文になる。未対応のContent-Type(415)でも同様に発火する見込み。

## 使用したスクリプト

- [panic-solver.py](files/panic/panic-solver.py)

## 学び・再利用できる手法

- - エラーハンドラの戻り値がそのまま応答になる点に注意
- - 既定パーサが生むエラー経路を入口として使う

- **フレームワーク既定パーサのエラーを誘発**（web）: ルートが単純でも、ボディパーサの失敗はグローバルエラーハンドラに到達する。不正JSONや未対応Content-Typeで誘発する。
  - 適用条件: エラーハンドラが機密を応答に含める

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:10 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:10 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,661 | `11245d7601d53b367bdbd68315e98e90ef4200f903015d77bedce637a2dc9b33` |
| 01-00-panic.tar.gz | 6,798 | `0e1c4ece1679843c92ada5f0b74f4e1392f2eb84616b613c9c0c4e932465ac3b` |
| .metis-derived/a36c855c37b24fec9d36e887ff4fed6c.bin | 30,720 | `2054a7314ce158ad21039a3b2aa48dc9f73549065520215680ebf1f57461590e` |
| .metis-web/1327a0fcd14d4f318f584640a3a21d06.bin | 31 | `5a1e992b1ce176b7620ed2155cd0400bddb5d7e926e702d10dec9bfa0a7aafaa` |

<sub>METIS writeup — 更新: 2026-11-23 20:10 JST</sub>
