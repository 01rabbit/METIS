# Cache Me If You Can

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | cache-me-if-you-can |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:39 JST） |
| Flag | `⟦answer:alpacahack-daily/cache-me-if-you-can.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | nginx, cache, cache-key, web |
| 問題URL | https://alpacahack.com/daily/challenges/cache-me-if-you-can |
| METIS run | `5617df8e5a0b49ffaaaa5a68f04b5fbb` |

## 概要

Flask は最初の /flag にだけダミーを返し、以降は FLAG を返す。nginx のキャッシュキーは既定の $scheme$proxy_host$request_uri でクエリ文字列を含むため、/flag?x=1 で最初の1回を消費させてから /flag を取得すると FLAG が得られる。

## 解析

proxy_cache_key 未指定のため既定キーに request_uri（クエリ込み）が使われる。バックエンドは状態（初回フラグ）を持つので、別キーのURLで初回を消費させればキャッシュ汚染されずに本物のFLAGが /flag のキャッシュミスで返る。

## 解法

1) GET /flag?x=1 （ダミーが返り、別キーでキャッシュ）。2) GET /flag （キャッシュミス→upstream 2回目→FLAG）。import urllib.request で2回GETするだけ。

## 使用したスクリプト

- [cache-me-if-you-can-solver.py](files/cache-me-if-/cache-me-if-you-can-solver.py)

## 学び・再利用できる手法

- キャッシュキーに何が含まれるかを必ず確認する
- 状態を持つ upstream は別キーで初回を消費させる

- **クエリ文字列でキャッシュキーを変えて upstream の初回応答だけ消費する**（web）: プロキシキャッシュのキーがクエリ文字列を含む場合、別クエリで初回リクエストを消費させ、本来のURLを後からミスさせて2回目以降の応答を得る。
  - 適用条件: upstream の応答が回数依存で、キャッシュキーに request_uri が含まれる（proxy_cache_key 未設定など）

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:39 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×8）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:39 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,583 | `856e1b44674b1a24e1a88a3b48ca11d0d4b1e13f656da04afe9f14fa6778db0f` |
| 01-00-cache-me-if-you-can.tar.gz | 877 | `537bf1b2582979a6bc234c0a97257236e3c6757fb2b37e2d2096942444eb26ce` |
| .metis-derived/cb6ca9d9e3644e7a91d2787d69c06a65.bin | 10,240 | `01987c6d75ff39c327d9604d23a9450e6fae7f98b880778a50da43606091504f` |

<sub>METIS writeup — 更新: 2026-11-24 12:39 JST</sub>
