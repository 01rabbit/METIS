# Noob programmer

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | noob-programmer |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:26 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/noob-programmer.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | uninitialized, got-overwrite |
| 問題URL | https://alpacahack.com/daily/challenges/noob-programmer |
| METIS run | `0439646bc1cd47969c4167ae26b01599` |

## 概要

初期化していないポインタに scanf で書き込む。直前の関数の name バッファがその場所に重なるので、任意の 8 バイト書き込みになる。

## 解法

name の 24 バイト目以降に printf@got（0x404008）を置き、部屋番号として win（0x4011b6）を 10 進数で入力した。次の printf が win になりシェルが起動した。

## 学び・再利用できる手法

- **初期化されていないスタック変数を前の関数のバッファで仕込む**（pwn）: 同じ深さで呼ばれる関数はスタック領域を共有する。前の関数の入力で、後の関数の未初期化ポインタを決められる。
  - 適用条件: 未初期化のポインタに scanf などで書き込み、Partial RELRO で GOT が書き込める

## 参考

- https://alpacahack.com/daily/challenges/noob-programmer

## METISの記録

- 期間: 2026-11-29 00:46 JST 〜 2026-11-29 01:26 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:26 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,749 | `66fa9bfa6925ca6ff9d11d53e8e975857bafdd798022e3ad6a786b18a9c73904` |
| 01-00-noob-programmer.tar.gz | 3,833 | `9975ed98bc700cd5a06fc4f8cb48057e6f6850195e9c68036c0aaf8eb5d8fd66` |
| .metis-remote/e5071cbe181b439b8e835ae284aa9e7f.recv | 144 | `8b93109accf37a2cdbef028290a9755d6bc4e908eaad35bde7d3644fcb98f0f8` |
| .metis-remote/fe1fea870dcc473bbeb1d8c68209157f.json | 652 | `d8cd1b8950e2af87d5909c102e2cbb93532488107c235a9a02016562ca2faf10` |

### 接続先

- 34.170.146.252:31203

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
