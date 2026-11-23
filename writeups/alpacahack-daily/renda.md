# Renda

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | renda |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:57 JST） |
| Flag | `⟦answer:alpacahack-daily/renda.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, javascript, obfuscation, xor |
| 問題URL | https://alpacahack.com/daily/challenges/renda |
| METIS run | `ee8ad0d8c88a417e8f3db41f1964e65a` |

## 概要

難読化されたJSのクリックカウンタ。カウントが一定値に達すると、2つの整数配列のXORでflag表示文字列が生成される。配列を静的に取り出してXORするだけで復元できる。

## 解析

javascript-obfuscator風の巨大な算術式(0x..+-0x..*..)で隠された整数リテラル配列 p と l があり、カウント到達時に String.fromCharCode(l[i]^p[i]) で DOM に出力される。クリックを10万回行う必要は無い。

## 解法

HTMLから const p=[...],l=[...] を正規表現で抜き出し、各要素を算術式のみ許可して評価(eval前に文字種を検証)し、chr(l[i]^p[i]) を連結する。

## 学び・再利用できる手法

- クリック回数ゲートは静的に迂回できる
- 難読化された算術式リテラルは数式評価だけで解ける

- **難読化JS内の定数配列XORを静的に復元**（rev）: カウント等のゲート後に実行される復号処理は、ゲートを動かさず定数配列を抜き出して同じ演算を再実装すれば得られる。
  - 適用条件: JSに整数配列2つとXORによる文字列生成がある

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-23 23:57 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:57 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,378 | `d64ee8587c6da55da5cc8d19abe1608a7bac98b75ffbd2ed2d00a4e8460c1242` |
| 01-00-index.html | 20,907 | `32c8342cdfbb5f89f93129532f8a5c236b936bdf6ab6e08ce6334c1a3f64ce1e` |

<sub>METIS writeup — 更新: 2026-11-23 23:57 JST</sub>
