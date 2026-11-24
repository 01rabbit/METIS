# vm1

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | vm1 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:08 JST） |
| Flag | `⟦answer:alpacahack-daily/vm1.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | jail, javascript, node-vm, prototype-chain, sandbox-escape |
| 問題URL | https://alpacahack.com/daily/challenges/vm1 |
| METIS run | `974c3ee1fdf341df858662e0fde58f72` |

## 概要

node:vm の runInNewContext に空オブジェクトを渡すサンドボックスで、コンテキスト外のホスト側 Function を constructor チェーンから取得し、process.env を読んでフラグを得る問題。

## 解析

サンドボックスのグローバルオブジェクトは空の {} をラップしており、その prototype チェーンにはホスト側の Object.prototype が残る。そのため this.constructor はホストの Object、this.constructor.constructor はホストの Function になる。Function はコンテキスト外のグローバル（process）を参照できるため、サンドボックス内の入力が任意のホスト関数を呼べる。

## 解法

1. 入力を this.constructor.constructor("return process.env.FLAG")() とする。
2. 戻り値の文字列がサービスの console.log に出力されるので、その行からフラグを取り出す。
3. ローカル再現は環境に node がなく未検証。ライブ接続で確認する想定。

## 使用したスクリプト

- [vm1-solver.py](files/vm1/vm1-solver.py)

## 学び・再利用できる手法

- vm は セキュリティ境界ではない。空の sandbox でもプロトタイプ経由でホストの Function に到達できる。
- constructor.constructor の連鎖で Function を得て、そこからホストのグローバルを参照する。

- **vm 空サンドボックスからの constructor.constructor によるホスト Function 取得**（misc）: runInNewContext(code, {}) のグローバルの constructor.constructor はホスト側 Function になり、Function("return process...")() でプロセス環境へ到達できる。
  - 適用条件: node:vm の runInNewContext/runInContext に、ホスト由来の prototype を持つ sandbox オブジェクトを渡している。入力コードを実行し結果が返る。
- **実行結果を出力する jail でのプロトタイプ連鎖によるグローバル到達**（misc）: サンドボックス内の式の戻り値がそのまま出力される場合、プロトタイプ連鎖で得た関数の戻り値（環境変数など）をそのまま表示させられる。
  - 適用条件: eval 結果が標準出力に表示される jail。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:08 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:08 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 394,604 | `26f6f90a25c0d39ae25953f3c89a4d7c6fee8befa2d6cdbdb475b6665a8425cc` |
| 01-00-vm1.tar.gz | 642 | `3589ce8fa2ae13edc0d7069f1cdca322fd1b846506b3984e5bfaf14be137999c` |
| .metis-derived/f44236820b53485cabc9cdfcdbacca10.bin | 10,240 | `7fd7f25741dbb8d414554549949a9f0924fbb69831140583c5779bbb9540d1e6` |
| .metis-derived/6dd23744ef43486da9ba8c9c54d510ec.bin | 209 | `b423f85896970db6dc87fed2b3e68248369a40e6a00b7edea5d1366c7b355608` |
| .metis-remote/0bea3a8d35dc4421b449382b143f173e.recv | 65 | `8b7cff0883263d7ebe30eb1add9d3dbb54a34ad50d68e451bfb9739c921b96b9` |

### 接続先

- 34.170.146.252:16579

<sub>METIS writeup — 更新: 2026-11-24 12:08 JST</sub>
