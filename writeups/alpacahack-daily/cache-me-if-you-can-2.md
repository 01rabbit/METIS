# Cache Me If You Can 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | cache-me-if-you-can-2 |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 01:03 JST） |
| Flag | `⟦answer:alpacahack-daily/cache-me-if-you-can-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | nginx, cache, race-condition, web |
| 問題URL | https://alpacahack.com/daily/challenges/cache-me-if-you-can-2 |
| METIS run | `bdc2a09d68364e498fdecc5a6c519636` |

## 概要

Flask は最初の /flag にだけダミーを返し、2回目以降は FLAG を返す。nginx は 200 を365日キャッシュし、キーは正規化された $uri。キャッシュが空のうちに /flag を同時に多数送ると、proxy_cache_lock がないため全てがバックエンドに届き、2本目以降の応答で FLAG を得られる。

## 解析

proxy_cache_key が $scheme$proxy_host$uri なので、クエリ文字列や %XX、//、# などの表記揺れは同じキーにまとめられ、表記の違いでキャッシュを避ける前作の解法は使えない。一方、nginx の既定では proxy_cache_lock が off で、同じキーへの同時のキャッシュミスはロックされずにすべて upstream に転送される。キャッシュに入るのは最初に完了した応答だけで、他の応答はそれぞれのクライアントにそのまま返る。最初の /flag を1本で送ってしまうとダミーがキャッシュされるため、新しいインスタンスで最初から同時に送る必要がある（一度失敗したのでインスタンスを作り直した）。

## 解法

新しいインスタンスを起動した直後に、30本の TCP 接続を先に張っておき、合図で一斉に `GET /flag` を送る。応答の集合は {ダミー, FLAG} になった。

```python
threads=[threading.Thread(target=worker) for _ in range(30)]
for t in threads: t.start()
start.set()  # all workers send GET /flag at once
```

## 使用したスクリプト

- [cache-me-if-you-can-2-solver.py](files/cache-me-if-/cache-me-if-you-can-2-solver.py)

## 学び・再利用できる手法

- キャッシュキーの正規化で表記揺れが封じられていても、キャッシュが空の瞬間の同時リクエストは別の抜け道になる
- 状態が一度きりの問題では、最初の1本を不用意に送らない

- **proxy_cache_lock のない nginx キャッシュへの同時ミスで upstream の2回目以降の応答を得る**（web）: nginx の proxy_cache は既定で proxy_cache_lock off のため、同じキーのキャッシュミスが同時に来るとすべて upstream に転送される。最初の応答だけが特別（ダミーなど）で後の応答が秘密を含む場合、キャッシュが空の状態で同じ URL を一斉に送れば、キャッシュされない側の応答から秘密を得られる。
  - 適用条件: nginx などのリバースプロキシキャッシュの前段で、upstream の応答が回数で変わる。キャッシュがまだ空の状態を用意できる（インスタンスの再起動など）

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 01:03 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×14）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 01:03 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,973 | `9ee8e50bd1ba029cbc11e409e5fc5f856b06034e1f409010b8e49b1d625354a7` |
| 01-00-cache-me-if-you-can-2.tar.gz | 905 | `fd9be811176499236c84a83255670133dd7858d29ee02ecf5b7ee70fb70a82f5` |
| .metis-derived/21d3976abdab4c62bcee6b5a4375d451.bin | 10,240 | `7084ae124d44afe321709f7498430e436e58215ef3d6266db810953299a090b7` |
| .metis-derived/1e59a162c3ce40af885a9757f747a338.bin | 10,240 | `7084ae124d44afe321709f7498430e436e58215ef3d6266db810953299a090b7` |

<sub>METIS writeup — 更新: 2026-11-24 01:03 JST</sub>
