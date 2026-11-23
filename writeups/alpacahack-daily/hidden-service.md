# hidden service

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | hidden-service |
| カテゴリ | misc |
| 配点 | 5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:49 JST） |
| Flag | `⟦answer:alpacahack-daily/hidden-service.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | docker-compose, lateral-movement, network-scan, env-leak |
| 問題URL | https://alpacahack.com/daily/challenges/hidden-service |
| METIS run | `e34370623fdf46a89f823d693710b0be` |

## 概要

公開サービスは nobody 権限の sh を渡すだけで flag を持たない。flag は compose の名前不明・ポート非公開の 2 つ目のサービスの環境変数 FLAG にある。同じ compose ネットワークに属するので、公開 shell から自ネットワーク (/20) の 1337 番ポートを走査し、見つけたもう一方の sh で `env` を実行して FLAG を読む。

## 解析

compose.yaml には `public` (ports 1337 公開、FLAG なし) と、名前が伏せられたサービス (同じイメージ、FLAG=...、ポート非公開) がある。同じイメージなので、隠しサービスも 1337 で socat + sh を待ち受ける。compose の既定ブリッジネットワーク内ではコンテナ間通信が許されており、名前がわからなくても IP 走査で到達できる。

## 解法

1. 公開 shell に base64 化した Python ワンライナーを送る (イメージに python3 がある)。
2. 自 IP の /20 を 128 スレッドで 1337/tcp に接続し、応答したホストに `env` を送り FLAG= 行を探す。
```python
net = ipaddress.ip_network(my_ip() + "/20", strict=False)
with ThreadPoolExecutor(128) as ex:
    for r in ex.map(grab, net.hosts()): ...  # grab: connect :1337, send 'env', collect
```
3. `HIT <ip> FLAG=...` 行から flag を取り出す。

## 使用したスクリプト

- [hidden-service-solver.py](files/hidden-servi/hidden-service-solver.py)

## 学び・再利用できる手法

- compose の非公開サービスは外部から見えないだけで、同じネットワークの隣接コンテナからは到達できる。
- サービス名がわからなければ、自分のサブネットを走査する。

- **compose 内部ネットワークの隣接サービス探索**（misc）: shell を取ったコンテナから自 IP のサブネットを並列で TCP 走査し、外部に公開されていない兄弟サービスを見つける。同じイメージなら同じポート・同じプロトコルで待ち受けているとみなし、接続して環境変数やファイルを読む。
  - 適用条件: コンテナ内で任意コマンドを実行でき、目的のサービスが同じ Docker ネットワークに居て、ネットワーク分離がないこと。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:49 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:49 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,712 | `19d4b042c044ed68991153f0ccdd1577c45786561238f7ba2ff92319fa8f16a6` |
| 01-00-hidden-service.tar.gz | 510 | `b7a3bb08e4f979b38ffd5eede5459047f74c8340d236f475434f39789ba88af0` |
| .metis-derived/b2887ef3653f4d2a9ed4a7be9b6a97bc.bin | 10,240 | `1ed0b3ea4daec0355953a0986e167b4b756386e92e6aa84fcb6f589e8952fbfc` |
| .metis-remote/6df739685e764bcd81c48d21783defc2.recv | 56 | `f241e044a81fccffd67c558936ceeb68fe08781d4ebd2d0f61ff492330c86812` |

### 接続先

- 34.170.146.252:32984

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
