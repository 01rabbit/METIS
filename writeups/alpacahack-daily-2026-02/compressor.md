# Compressor

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | compressor |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:16 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/compressor.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | compression-oracle, crime |
| 問題URL | https://alpacahack.com/daily/challenges/compressor |
| METIS run | `0e6274478caf44d6b843c36bc70f6c18` |

## 概要

flag + 入力 を zlib で圧縮したサイズだけが返る（CRIME 型の長さオラクル）。

## 解析

1 文字ずつ足して最小サイズを選ぶ単純な方法は、本番のフラグでは同点が多く失敗した。ビーム探索の改良版も英単語の並ぶフラグで失敗した。

## 解法

Codex レーンが作った solve.py（既知の接頭辞のすべての接尾辞と 2 種類の位置合わせでサイズを集計して同点を崩す）を metis remote pipe で動かし、72,900 回の問い合わせで復元した。

## 学び・再利用できる手法

手元のダミーのフラグがランダムな文字列だと、英単語のフラグで起きる同点を見逃す。テストには実在しそうなフラグを含める。

- **zlib の圧縮サイズのオラクルで、複数の問い合わせの集計で同点を崩す**（misc）: 1 回の比較では 1 バイト未満の差がハフマン符号に埋もれる。接尾辞や位置合わせを変えた複数の問い合わせのサイズを合計すると判別できる。
  - 適用条件: secret + 入力 の圧縮後の長さだけが分かる

## 参考

- https://alpacahack.com/daily/challenges/compressor

## METISの記録

- 期間: 2026-11-29 00:44 JST 〜 2026-11-29 01:16 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×4, sandboxed_dynamic_execution ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:16 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,550 | `675e73acc31df85be162ac2b8f006e8410d04bd3c95bf77d2e146d6e679bb360` |
| 01-00-compressor.tar.gz | 866 | `d67432dbb2ebddb5c07eb7bea903622811c0c0d4da8fe47771ec1c69f7aa8cbe` |
| .metis-remote/7fae0b5cbc8d4f8db044347f1bd5cf71.recv | 201,597 | `35c6a5302ab37178f7d891803c2c19e53df8e894c1df404b34393f4e3b95a525` |
| .metis-remote/bb3849f0b0a2441381c22bfde8266119.recv | 1,048,576 | `849108fa17345783eea917cf52411b76995e6d4177792fee1756794544896b31` |

### 接続先

- 34.170.146.252:49193
- 34.170.146.252:5545

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
