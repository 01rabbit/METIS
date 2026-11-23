# Beat the Alpaca Lord

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | beat-the-alpaca-lord |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/beat-the-alpaca-lord.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | json, parser-differential, go, flask |
| 問題URL | https://alpacahack.com/daily/challenges/beat-the-alpaca-lord |
| METIS run | `dcbd288fb40c4c149dcaa9244b5b5c28` |

## 概要

Flask のバリデーションと Go の JSON デコーダの解釈差（キー大文字小文字の無視）を突き、検証を通した後に Go 側で上書きして flag を得る。

## 解析

Flask は完全一致キー atk 等のみ検証し余分なキーを許容してそのまま Go へ転送する。Go の encoding/json は構造体フィールドとキーを大文字小文字無視で照合し、重複キーは後勝ちとなるため、ATK 等で値を上書きできる。Python 側の上限 500 を回避できる。

## 解法

POST /api/fight に {"atk":1,"int":1,"luk":1,"def":1,"dex":1,"ATK":400,"INT":400,"LUK":400,"DEF":500,"DEX":500} を送る。Go 側は合計 1200 / 1000 と解釈し flag を返す。

## 使用したスクリプト

- [beat-the-alpaca-lord-solver.py](files/beat-the-alp/beat-the-alpaca-lord-solver.py)

## 学び・再利用できる手法

- 多層構成ではパーサ間の差異（大文字小文字・重複キー）を疑う
- Go の json.Decode のエラー無視や case-insensitive マッチに注意

- **JSON パーサ差異による検証バイパス**（web）: フロントの厳密キー検証と、バックエンド(Go)の大文字小文字無視・重複キー後勝ちのデコードの差で値を上書きする。
  - 適用条件: 検証層が未知キーを許容しそのまま JSON を下流へ転送する。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,266 | `2446ea4b66054179f84d26daa05de2460045a9d4e703d2a5aff80fe2538e84c9` |
| 01-00-beat-the-alpaca-lord.tar.gz | 2,505 | `5993e8099033a15a9c93fd6fb15bbae1e78019c985d1c544a3e0338591a8a19b` |
| .metis-derived/b1557ccbca0342fcb706f07d34fdb62e.bin | 20,480 | `3b81210afd556150f792f8791e76e9bcc372956dba2c6b2f0d3176e1692898a7` |
| .metis-web/cf316062da3c47edad3fb22c1d1b29e3.bin | 112 | `d11daf1fd029ea9f73ce64c4c8247494e66e2f7a0cf702b585fc9c94c94cb0c8` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
