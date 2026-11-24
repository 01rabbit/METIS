# Decimal float 101.0

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | decimal-float-101-0 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:45 JST） |
| Flag | `⟦answer:alpacahack-daily/decimal-float-101-0-decimal-float-101.0.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, floating-point, decimal64, bid |
| 問題URL | https://alpacahack.com/daily/challenges/decimal-float-101-0 |
| METIS run | `1d00ff430fe84aa980e8d49fa5265e92` |

## 概要

_Decimal64 の 0.1dd と値は等しいがビット表現が異なる 64bit 値を 16 進で入力させる問題。十進浮動小数点は同じ値を複数の表現（cohort）で持てるので、係数と指数をずらした表現を送る。

## 解析

chal.c は 0.1dd のビット列を hint として表示し、入力した 64bit を _Decimal64 として x_dd == y_dd かつ memcmp が異なることを要求する。GCC の x86 では BID 形式で、hint 31A0000000000001 は指数フィールド 397（バイアス 398 なので 10^-1）、係数 1。十進浮動小数点は正規化されないため、係数 10・指数 -2 も同じ値 0.1 を表す。

## 解法

hint から指数 e と係数 c を取り出し、((e-1)<<53)|(c*10) = 318000000000000A を送る。値は等しく、表現は異なるので win() が flag を出す。

## 使用したスクリプト

- [decimal-float-101-0-solver.py](files/decimal-floa/decimal-float-101-0-solver.py)

## 学び・再利用できる手法

- 十進浮動小数点（IEEE 754 decimal）は同じ値に複数の表現（cohort）があり、== と memcmp が一致しない
- BID64 は指数 10bit（バイアス 398）と係数 53bit に分かれる（大きい係数の場合を除く）
- 配布物の取得が途中で切れたときは、配布元から取り直して codex add-file で run に追加する

- **IEEE 754 decimal cohorts: equal value, different encoding**（misc）: _Decimal64 などの十進浮動小数点は正規化されないため、係数×10・指数-1 の別表現が同じ値になる。値の比較は等しく、バイト比較は異なる入力を作れる。
  - 適用条件: 十進浮動小数点の値の等価とビット表現の差を両方要求するチェック。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:45 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:45 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,115 | `a7431cf3b8822f874bc17deb5d0ba332dd20b38b90161cbf9c5a36ac87621afe` |
| .metis-added/decimal-float-101-0.tar.gz | 8,853 | `a481128953405b08532036cec079a64684438b5a65005e62c8c718741357a43f` |
| .metis-remote/5810e43b7c074586ab269f543a447f5e.recv | 97 | `85654c9124ccef6b44026e5cf359548fde694c5af6a6c6f63226f5335d31f1ba` |

### 接続先

- 34.170.146.252:15020

<sub>METIS writeup — 更新: 2026-11-24 12:45 JST</sub>
