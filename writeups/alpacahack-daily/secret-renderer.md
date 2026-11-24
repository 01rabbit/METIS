# Secret Renderer

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | secret-renderer |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:33 JST） |
| Flag | `⟦answer:alpacahack-daily/secret-renderer.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, nginx, cache-deception, admin-bot |
| 問題URL | https://alpacahack.com/daily/challenges/secret-renderer |
| METIS run | `f48c0ba794b6475a965e0baddce6949f` |

## 概要

nginx が拡張子 .css/.js のパスを拡張子だけで proxy_cache する一方、Flask の /render/<lang> は任意の lang を受け付ける。admin bot に /render/xxx.css を踏ませると FLAG 入りの応答がセッション無視でキャッシュされ、同じ URL を未認証で取得できる。

## 解析

nginx の location ~* \.(css|js)$ は静的ファイルか否かを確認せず、動的ページも 200 なら 7 日キャッシュする。キャッシュキーは scheme+host+URI で Cookie を含まず、Vary も無視される。/render/<lang> は未知の lang を en にフォールバックするため、末尾 .css を付けても秘密入りページが返る。

## 解法

1. POST /report に url=http://nginx:3000/render/en<rand>.css を送る (bot が admin セッションで FLAG を登録後にアクセスし、nginx がキャッシュ)。2. 外部から GET /render/en<rand>.css を未認証で行うとキャッシュされた応答に FLAG が含まれる。 正規表現 Alpaca\{[^}]*\} で抽出。

## 使用したスクリプト

- [secret-renderer-solver.py](files/secret-rende/secret-renderer-solver.py)

## 学び・再利用できる手法

- 拡張子ベースのキャッシュ規則は動的パスにも適用される (web cache deception)
- キャッシュキーにセッションが含まれるか常に確認する

- **拡張子ベースのキャッシュ規則を使った Web Cache Deception**（web）: 動的ページの URL 末尾に .css などを付けてキャッシュ対象にし、被害者(bot)に先にアクセスさせて秘密入りの応答を保存させ、攻撃者が同 URL を取得する。
  - 適用条件: プロキシが拡張子だけでキャッシュを決め、キーに認証情報を含まない。バックエンドが余分な拡張子付きパスを受理する。被害者を誘導できる。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:33 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×11）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:33 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,154 | `e13b4125b9ecbe5ede4d9cd8a3996bb5ed3f22f5885a53614cd5429950e193e2` |
| 01-00-secret-renderer.tar.gz | 2,928 | `528eef4173ea33cccc76a8bd8b9267fc4436b450c7fb2b45c802d12b6033a3d1` |
| .metis-derived/cecbaf1601dd44218476a99161c8bb11.bin | 20,480 | `c2ad7b387af4e50f5c0c6717d6b96f7be452cff53dce6d49823dec7cd35ec604` |

<sub>METIS writeup — 更新: 2026-11-24 12:33 JST</sub>
