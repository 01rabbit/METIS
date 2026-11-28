# pyjs

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | pyjs |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:09 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/pyjs.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | polyglot |
| 問題URL | https://alpacahack.com/daily/challenges/pyjs |
| METIS run | `bb6b33f7371841b88b572564a088af3c` |

## 概要

同じ 1 行を python3 -c と node -e の両方で実行し、それぞれ決められた文字列を出力させる。

## 解法

eval({1:"console.log('I LOVE SECCON')",True:"print('I LOVE ALPACA')"}[1]) を送った。Python では 1 と True が同じキーになり後者が、JavaScript では '1' と 'True' が別のキーになり前者が選ばれる。

## 学び・再利用できる手法

- **Python と JavaScript の辞書キーの違いで分岐するポリグロット**（misc）: Python は 1 == True でキーが衝突し、JavaScript はキーを文字列化する。eval で各言語の文を実行できる。
  - 適用条件: 1 行のコードを Python と Node の両方で実行して出力を検査する

## 参考

- https://alpacahack.com/daily/challenges/pyjs

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 01:09 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:09 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,667 | `4e51861787ed064600319676c0bfa13c2eb47c7f9af9cfadafae51f01257c3db` |
| 01-00-pyjs.tar.gz | 654 | `4af75732f9ba9e9e99e096ec3c670a5994d6efcbf5184748b227b9bd2e20348c` |
| .metis-remote/ec1c01eb5e444da8a7b7c7e5000f2103.recv | 56 | `930e7503d4b541842da4e60acca47a5835e52b30f55f1791c39208e87da4a014` |
| .metis-remote/06aa8247d4bf49c6a1c90c05f56e4c83.json | 344 | `189e08a8b2e232b9e72342df6f655732f1a50ba4b6b68dc8c81fb79e0428b1f6` |

### 接続先

- 34.170.146.252:60581

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
