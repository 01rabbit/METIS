# C++ flag checker

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | cpp-flag-checker |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:05 JST） |
| Flag | `⟦answer:alpacahack-daily/cpp-flag-checker-c-flag-checker.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, c++, transform, elf |
| 問題URL | https://alpacahack.com/daily/challenges/cpp-flag-checker |
| METIS run | `b182f6636a124baea99355201bdd308e` |

## 概要

C++製フラグチェッカー。入力を std::transform で位置依存の単純な可逆変換にかけ、62バイトの定数配列と比較する。定数と変換式を逆算してフラグを復元した。

## 解析

encode はラムダ (c, k) -> (c ^ 0x55) + k*k*k (mod 256) を二つ目の入力範囲 k=10+i (iota 的な連番) と組み合わせて適用する。mangled symbol からラムダ・array<uchar,62>・transform が読め、構造が把握できる。

## 解法

1) ELF の symtab から encoded(0x3060, 62B) と encode/lambda を特定。2) ラムダを逆アセンブルし xor 0x55 と k^3 加算を確認。3) 先頭 'A' から k=10 と推定、2文字目で k=11 と整合。4) python: flag[i]=((e[i]-(10+i)**3)&255)^0x55。5) sandbox 実行で Correct を確認。

## 使用したスクリプト

- [cpp-flag-checker-solver.py](files/cpp-flag-che/cpp-flag-checker-solver.py)

## 学び・再利用できる手法

- C++ の mangled symbol は型・ラムダ・テンプレート引数のヒントになる
- 既知プレフィックス(Alpaca{)から位置依存キーを推定する

- **既知プレフィックスで位置依存キーストリームを推定**（rev）: byte単位の可逆変換で、キーが位置に依存する場合、既知の先頭文字から最初の数バイトのキーを求めて規則(連番・累乗)を推定する。
  - 適用条件: 定数テーブルと比較するチェッカーで、フラグ形式が既知。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:05 JST
- 使用アクション数: 21（official_flag_submission_browser ×1, read_only_artifact_analysis ×19, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,629 | `7cacd25d8aa1dd8c0f3bf3dff6e96029bfa037798476f0bf225d79a0283409d4` |
| 01-00-cpp-flag-checker | 24,936 | `44acaa2fe5b4b6c15d8dcf063f17377978e00be2f6b8e79dc24893be6459c6ea` |

<sub>METIS writeup — 更新: 2026-11-24 12:05 JST</sub>
