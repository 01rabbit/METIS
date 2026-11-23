# Compile time flag checker

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | compile-time-flag-checker |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:57 JST） |
| Flag | `⟦answer:alpacahack-daily/compile-time-flag-checker.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, c++, constexpr, convolution, xoshiro |
| 問題URL | https://alpacahack.com/daily/challenges/compile-time-flag-checker |
| METIS run | `cc62e7521b344d159443aa65e6950884` |

## 概要

C++ constexpr でフラグと xoshiro128++ 由来の奇数列の畳み込み(mod 256)を期待値と比較するチェッカー。PRNG を再現し三角方程式として逆算してフラグを復元した。

## 解析

出力は a*b の畳み込み(uint8 の自然なオーバーフロー)。b は固定シードの xoshiro128++ から決まる奇数列で、b[0] が奇数なので mod 256 で可逆。out[K]=sum a[i]b[K-i] は a[K] について下三角になる。

## 解法

PRNG を Python で再実装し b を生成。a[K]=(e[K]-sum_{i<K} a[i]b[K-i])*inv(b[0]) mod 256 を K=0..n-1 で順に解く(n=(len(e)+1)/2=76)。再畳み込みで全151要素の一致を確認。

## 学び・再利用できる手法

- テンプレート/constexpr の見た目に惑わされず、中身は単純な算術として Python で再実装する
- mod 2^k の畳み込みは先頭係数が奇数なら逐次逆算できる

- **Invert mod-256 convolution with odd leading coefficient**（rev）: 畳み込み出力から入力を、先頭係数の逆元を使った前進代入で復元する。
  - 適用条件: カーネルが既知で先頭要素が奇数、演算が mod 2^k。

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
| 00-problem.html | 389,100 | `55dd937049745128c2ab5ab179550ff1281afe521fb41284703b3d35301c5938` |
| 01-00-compile-time-flag-checker.tar.gz | 1,634 | `281d21b7d8bd63a8fbdf3e01824e2de88ad6f20517e8660d3dd0af5d23c38f31` |
| .metis-derived/44b1f05084ec4c5bbe09d0a4401364c4.bin | 10,240 | `eabc1ca8cf5067f1c243a209ab507fd8be6bd074166d6ef777ca255075de8d1c` |

<sub>METIS writeup — 更新: 2026-11-23 23:57 JST</sub>
