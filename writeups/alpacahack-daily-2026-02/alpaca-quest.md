# Alpaca Quest

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | alpaca-quest |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:53 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/alpaca-quest.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | android, jadx |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-quest |
| METIS run | `8668a1f6a3494b4790d9cda8de1cd0df` |

## 概要

Android の APK。MainActivity が TextView にフラグの文字列リテラルを直接設定している。

## 解法

サンドボックスで jadx を classes3.dex だけに掛け（APK 全体ではメモリ上限を超えた）、MainActivity.java から文字列を読んだ。

## 学び・再利用できる手法

- **大きな APK はアプリのコードがある dex だけを jadx で逆コンパイルする**（rev）: APK 全体の逆コンパイルが重いときは、strings で目的のパッケージを含む dex を選んで処理する。
  - 適用条件: jadx が APK 全体でメモリや時間の上限に当たる

## 参考

- https://alpacahack.com/daily/challenges/alpaca-quest

## METISの記録

- 期間: 2026-11-29 00:46 JST 〜 2026-11-29 00:53 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, sandboxed_dynamic_execution ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:53 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,274 | `e8194ec561433df47df7e9bff2654153238a3b5d3b709318e61c229fbeb6be01` |
| 01-00-alpaca-quest.apk | 5,595,596 | `e50b2108fc37fea71238c43336c6829d728dc7598cba23ce956029d8e6c99221` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
