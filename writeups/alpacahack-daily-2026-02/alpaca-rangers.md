# Alpaca Rangers

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | alpaca-rangers |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:12 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/alpaca-rangers.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | php, lfi |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-rangers |
| METIS run | `bf1ba38abc8e40648a369fa49fa782e4` |

## 概要

?img= に渡したパスを file_get_contents で読む。先頭の / と .. だけを禁止しているので、file:// ラッパーで /flag.txt を読める。

## 解法

?img=file:///flag.txt を要求し、img タグの data URI の base64 を復号した。

## 学び・再利用できる手法

- **PHP のストリームラッパーでパスの先頭文字の検査を回避する**（web）: file:///flag.txt や php://filter は / で始まらず .. も含まないので、単純な文字列検査を通る。
  - 適用条件: file_get_contents にユーザー入力を渡し、先頭の / と .. だけを禁止している

## 参考

- https://alpacahack.com/daily/challenges/alpaca-rangers

## METISの記録

- 期間: 2026-11-29 00:46 JST 〜 2026-11-29 01:12 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:12 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,718 | `3db378e72e0c340587c1664db6cc810c6c4b4d35eaa130244068e0291a9ac5bd` |
| 01-00-alpaca-rangers.tar.gz | 1,269,716 | `425d8ce8b9c84680ffb3977189abf5e397b099d77bc7ce367e495672b62df4cc` |
| .metis-web/f85fda5669d74adaac73a19483c5e4c9.bin | 1,375 | `0c2daa4e3b0eda632f62b4657f6300fd2a317484946bfe56ae52345f79754faf` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
