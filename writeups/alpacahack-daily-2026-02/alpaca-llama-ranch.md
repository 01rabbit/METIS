# Alpaca-Llama Ranch

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | alpaca-llama-ranch |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:24 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/alpaca-llama-ranch.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | integer-overflow |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-llama-ranch |
| METIS run | `db6e45cee5bc4999bc715244b8fc4a50` |

## 概要

符号なし整数の和が 0 に巻き戻るため、境界検査を通った後の書き込みループが .bss の外まで進む。SIGSEGV のハンドラが /bin/sh を起動する。

## 解法

alpaca=4294967295、llama=1 で和を 0 にし、多数の 0 を書き込んで未割り当て領域で落とした。ハンドラが起動したシェルで /flag.txt を読んだ。

## 学び・再利用できる手法

- **符号なし加算の巻き戻りで長さ検査を回避する**（pwn）: a + b > limit の検査は a=0xffffffff, b=1 で和が 0 になり通過する。その後のループは a を上限に回る。
  - 適用条件: 長さの合計を符号なし整数で検査し、個々の値で別に書き込む

## 参考

- https://alpacahack.com/daily/challenges/alpaca-llama-ranch

## METISの記録

- 期間: 2026-11-29 00:49 JST 〜 2026-11-29 01:24 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:24 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,825 | `a34d171464551970f49ac8511d95655e994bd12762aa562a9d93c87c41142f67` |
| 01-00-alpaca-llama-ranch.tar.gz | 4,194 | `38dd31c4f1bdcf256c96a0d63b74d40566f6e6779fefae80544894640bc69e7e` |
| .metis-remote/282b724df4c949aabb3fe127d5acc0db.recv | 75,617 | `a2ed4792216ed71d0941ff639667fddaba1bac4c3f00ae0a52edfdce91fc1d2d` |

### 接続先

- 34.170.146.252:49231

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
