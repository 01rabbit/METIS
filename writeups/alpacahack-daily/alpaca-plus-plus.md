# Alpaca++

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-plus-plus |
| カテゴリ | misc |
| 配点 | 1.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:27 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-plus-plus.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | welcome, unicode |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-plus-plus |
| METIS run | `92c3475d26f545728ec0ae62d5464e47` |

## 概要

Unicode のコードポイントで 🦙（U+1F999）の直後にある絵文字を答える Welcome 問題。答えは 🦚（U+1F99A, PEACOCK）。

## 解析

問題文が、🦙 の次のコードポイントにある絵文字をフラグ形式で答えるよう求めている。ord('🦙') は 0x1F999 なので、+1 の 0x1F99A が答えになる。

## 解法

```python
print('⟦answer:alpacahack-daily/alpaca-plus-plus.md:solution#1⟧')
```
出力: ⟦answer:alpacahack-daily/alpaca-plus-plus.md:solution#2⟧

## 使用したスクリプト

- [alpaca-plus-plus-solver.py](files/alpaca-plus-/alpaca-plus-plus-solver.py)

## 学び・再利用できる手法

- 文字の前後関係は ord()/chr() で確かめる。見た目や名前の並びから推測しない

- **Unicode コードポイントの隣接文字を計算する**（misc）: 文字の前後を問う問題は ord() でコードポイントを取り、±1 して chr() で戻せば確実に求まる。
  - 適用条件: Unicode 上の順序を問う問題

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:27 JST
- 使用アクション数: 1（official_flag_submission_browser ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 379,838 | `600f7a65b1b0fb35149fccee8a0a3ef7faecf66ba82f5d6474672eb1f5640e20` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
