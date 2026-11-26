# the-future-path

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | the-future-path |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:31 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/the-future-path.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, prng, mersenne-twister, python-random |
| 問題URL | https://alpacahack.com/daily/challenges/the-future-path |
| METIS run | `146c87b66547468db61ec528e010f2c8` |

## 概要

Python random の getrandbits(32) を無制限に出力するメニューがある。624個集めて状態を復元し、表示されるスキップ数 i だけ進めた次の値を当てて flag を得た。

## 解析

rng = random.Random(secrets.randbits(64)) を使う。メニュー1は rng.getrandbits(32) を回数制限なく表示する。メニュー2は secrets.randbelow(128) の i だけ出力を読み飛ばして i を表示し、次の getrandbits(32) を当てさせ、正解なら FLAG を出す。MT19937 は624語の状態を持ち、出力の調整は逆変換できる。

## 解法

インスタンスを起動して接続先を許可し、tfp-solver/pipe_solve.py を metis remote pipe で動かした。1 を624回送って出力を読み、各値を untemper して624語の状態を作り、Random.setstate((3, state+[624], None)) で複製する。続けて 2 を送り、表示された i だけ複製を進めた次の値を答えると flag が出た（flag はソルバーの標準エラーに出る）。ワーカーはプロトコルを同じにした mock.py に対してこのソルバーが通ることを確かめていた。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/the-future-p/solve.py)
- [pipe_solve.py](files/the-future-p/pipe_solve.py)
- [mock.py](files/the-future-p/mock.py)

## 学び・再利用できる手法

Python の random から32ビット出力を624個続けて得られれば、untemper して setstate するだけで以後の出力をすべて予測できる。

- **MT19937 の出力624個から状態を復元して以後を予測する**（crypto）: getrandbits(32) の連続出力624個を untemper すると内部状態がそろう。random.setstate で複製し、読み飛ばしがあればその数だけ進めてから予測する。
  - 適用条件: Python の random など MT19937 を使い、32ビット出力を連続して624個観測できる場合。

## 参考

- https://alpacahack.com/daily/challenges/the-future-path

## METISの記録

- 期間: 2026-11-26 17:10 JST 〜 2026-11-26 17:31 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:31 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,811 | `fd77c650cc81a27177264bea5f35218e33fee1351810b09b26ded477d5c1e2fe` |
| 01-00-the-future-path.tar.gz | 1,098 | `a1076ec1e29ae97e44a9d1ed3305740c8bc6fcc53b509f56233669c4faa61f4c` |
| .metis-remote/bb6776ea158b4480af6b90b556ad9593.recv | 17,625 | `2dde49c3a1ed31d76b2979525aa43147f66182daa04bb080ed19562c521d1664` |

### 接続先

- 34.170.146.252:17417

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
