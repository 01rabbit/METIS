# Día Nacional de la Alpaca

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-day |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 22:34 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-day-día-nacional-de-la-alpaca.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, welcome, trivia, alpaca |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-day |
| METIS run | `cb8c0b8abd6a4201bc3465bf3a04fd47` |

## 概要

アルパカの品種を問う知識系の Welcome 問題。説明文中の『巻き毛状の繊維でふわふわした外見』に当たる品種名を小文字で答え、Alpaca{...} 形式で提出する。サーバーやファイルは不要。

## 解析

問題文のヒントが示す特徴（縮れた（クリンプのある）繊維で毛がふんわりと密集した見た目）は、2品種のうち Huacaya の特徴に一致する。もう一方の Suri は長く絹のような光沢のある繊維で、縮れがなく pencil locks を持つ。観測はステートメントのテキストに基づき、外部の一次資料は確認していない。

## 解法

1. ステートメントの説明とヒントを読む。
2. アルパカの2品種（Huacaya / Suri）の繊維の特徴を比較する。
3. 縮れた繊維でふわふわの品種は Huacaya。
4. 形式に従い小文字で書く: ⟦answer:alpacahack-daily/alpaca-day-día-nacional-de-la-alpaca.md:solution#1⟧（実際の提出は Daybreak が公式に行う）。

## 学び・再利用できる手法

- 知識問題は説明文の特徴語を、候補となる品種の特徴と照合する。
- 形式指定（小文字、英語名、ラッパー形式）を最後に確認する。

- **説明文の特徴語から候補を照合する知識問題**（misc）: 問題文の特徴記述を、候補の既知の特徴と照合して答えを選び、指定の形式で整形する
  - 適用条件: 答えが一般知識で決まり、外部アクセスやファイル解析が不要な Welcome 級の問題

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 22:34 JST
- 使用アクション数: 1（official_flag_submission_browser ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 22:34 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,629 | `41dd11c1d0855ebdd6d6c3519743be887451e10bdb46e55aeb60149158e29a44` |

<sub>METIS writeup — 更新: 2026-11-23 22:34 JST</sub>
