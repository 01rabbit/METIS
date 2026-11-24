# NOP Variant

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | nop-variant |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/nop-variant.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | x86, nop, modrm, sib |
| 問題URL | https://alpacahack.com/daily/challenges/nop-variant |
| METIS run | `11bc210fd9f14531b93453db3c23ec6c` |

## 概要

x86 の多バイト NOP (0F 1F /0) を別のエンコーディングで8バイトに収め、既知 NOP と6バイト以上異なる入力を作る問題。ModRM/SIB の別形式を使う。

## 解析

prefix と予約NOP(0F 18-1E)は禁止だが 0F 1F /0 は許可。既知の 0F 1F 84 00.. と6バイト以上違う必要があり、0F 1F 固定なので残り6バイト全てが異なる必要がある。mod=00,rm=100 で SIB の base=101 だと disp32 が付き、8バイト長になる。

## 解法

0F 1F 04 25 01 01 01 01 (nop DWORD PTR ds:disp32) を hex で送る。ModRM=04, SIB=25, disp32 全バイト非0で6バイト差分、1命令8バイト。

## 使用したスクリプト

- [nop-variant-solver.py](files/nop-variant/nop-variant-solver.py)

## 学び・再利用できる手法

- SDM の ModRM/SIB 表から同長の別エンコーディングを探す
- 差分バイト数の制約は固定バイトを数えて逆算

- **ModRM/SIBで同一命令の別エンコーディングを構成**（rev）: 命令長を保ったまま ModRM mod/rm と SIB base=101 の disp32 形式を使いバイト列を変える。
  - 適用条件: プレフィックス禁止で長さ固定のバイト列制約

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,717 | `f5d9fb5ce2b257a02e3deff0de81b96de0bb32ae848cd3f2c981d32b8f0eb452` |
| 01-00-nop-variant.tar.gz | 1,858 | `55b146114b778060d790373c45d5d1f012dc5cfed53d1c7dc18f9bf70cd4485b` |
| .metis-derived/0e3828c1632347098896356ebb22bf22.bin | 10,240 | `bc4b59024a63c3c021b60da9c290d3158935757ed78fc585af9035bbf3e4fb96` |
| .metis-remote/a38ff39087ee409bb18f747bd83b1152.recv | 232 | `09b284b24f25f9d96af1e284e237d88aba22a362ca02c6ac54cab2dd5ecba53f` |

### 接続先

- 34.170.146.252:56021

<sub>METIS writeup — 更新: 2026-11-24 00:43 JST</sub>
