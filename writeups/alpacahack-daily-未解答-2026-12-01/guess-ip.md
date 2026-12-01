# guess-ip

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | guess-ip |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 未着手 |
| Flag | - |
| タグ | blocked |
| 問題URL | https://alpacahack.com/daily/challenges/guess-ip |
| METIS run | `fb2485982b2e4b8fa194c62567fc79e9` |

## 概要

アプリが SO_BROADCAST を付けて UDP を送るので、10.255.255.255 を指定すれば隠れたサーバーが応答する、という解法は用意できた。しかし問題サーバーの起動が「Failed to spawn an instance」で失敗し、本番で確かめられなかった（マスターの指示で打ち切り）。

## METISの記録

- 期間: 2026-12-01 15:14 JST 〜 2026-12-01 15:19 JST
- 使用アクション数: 1（read_only_artifact_analysis ×1）

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,906 | `014e2a09923866c67001bb7e09ce97d7a5276d76ac813660ba67d230b6d3c397` |
| 01-00-guess-ip.tar.gz | 1,152 | `3fda6987b409d6fbfb60142aafce6657da81b3080de7ad844d0503b045f74eca` |

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
