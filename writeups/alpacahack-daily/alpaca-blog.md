# Alpaca Blog

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-blog |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-blog.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, oracle, search, flask |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-blog |
| METIS run | `b2e18d4d077f41d886172b73c2ad8555` |

## 概要

検索結果からFlag記事を除外するが、マッチ有無で <ul> の描画が変わるため、q の前方一致ブールオラクルで 1 文字ずつフラグを復元する。

## 解析

app.py は q を title/content の部分一致で絞った後に Flag 記事を除外して描画する。マッチ 0 件なら filtered=None で <ul> が出ず、Flag のみマッチした場合は空リストで <ul> だけが出る。この差が Flag 内容に対するオラクルになる。

## 解法

q='⟦answer:alpacahack-daily/alpaca-blog.md:solution#1⟧' まで繰り返す。他記事に 'Alpaca{x' は含まれないので誤検知しない。

## 使用したスクリプト

- [alpaca-blog-solver.py](files/alpaca-blog/alpaca-blog-solver.py)

## 学び・再利用できる手法

- 表示から除外してもフィルタ前の検索結果が副作用として漏れる
- 描画の有無や件数の差はブールオラクルになる

- **検索フィルタ後除外によるブールオラクル**（web）: 秘匿レコードを出力直前に除外しても、マッチの有無で応答構造が変わるなら部分一致検索で内容を 1 文字ずつ復元できる。
  - 適用条件: 検索対象に秘匿データが含まれ、マッチ有無で応答に差が出る

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,469 | `7bdbeb31dc7aa5c7bb954038e05a709f9c4474de8fd78231e585019813a0ecba` |
| 01-00-alpaca-blog.tar.gz | 2,970 | `a87549b493f7a13fb64df6d11294516c5c2fd5639bf40dd4d7910252a587bd4d` |
| .metis-derived/df47fff5b96a4d848e92471fdea4b56e.bin | 20,480 | `995d70f25a543d30ed84a9f917b5aafa5cded0cc10ac72ff3f260a9a7dce4b7d` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
