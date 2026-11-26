# flags-for-the-flag

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | flags-for-the-flag |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:15 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/flags-for-the-flag.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, unicode, emoji, encoding |
| 問題URL | https://alpacahack.com/daily/challenges/flags-for-the-flag |
| METIS run | `97d751d727eb4581bd5556c6f1456671` |

## 概要

flag の英字を Regional Indicator Symbol（国旗絵文字の構成文字）に置き換えた文字列が配られている。逆写像で英字に戻し、大文字小文字は flag 形式から補って復元した。

## 解析

chal.py は FLAG の英字 c を bytes([0xF0,0x9F,0x87,0xA6 + (ord(c.upper())-ord('A'))]).decode() で置き換える。これは大文字化した A〜Z を U+1F1E6〜U+1F1FF に対応させる変換で、{ と } はそのまま残る。output.txt は2文字ずつ並ぶと国旗に見える。

## 解法

chr(ord(c) - 0x1F1E6 + ord('a')) で英字に戻した。大文字小文字の区別は変換で失われるが、flag 形式から先頭の Alpaca の A だけを大文字にし、括弧内は小文字とした。復号結果は Unicode の特定の組が特定の意味を持つという趣旨の英文になる。オフラインで完結したので、Daybreak は候補の提出だけを行った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

国旗絵文字は U+1F1E6 から始まる Regional Indicator 2文字の組でできている。大文字化を含む変換で失われた情報は、flag 形式などの既知の書式で補う。

- **Regional Indicator Symbol を英字に戻す**（misc）: 国旗絵文字を構成する U+1F1E6〜U+1F1FF は A〜Z に1対1で対応するので、コードポイントから 0x1F1E6 を引いて英字に戻せる。
  - 適用条件: 出力が国旗絵文字や Regional Indicator の並びになっている場合。大文字小文字の区別は失われるので書式から補う。

## 参考

- https://alpacahack.com/daily/challenges/flags-for-the-flag

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:15 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:15 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,811 | `974f5c08f627fc0c09d6de7578e99e16b955d23be2e34575942dff57865043e2` |
| 01-00-flags-for-the-flag.tar.gz | 461 | `3813d813d18abf286f8572b3f16752794eb4df17caaecb8f9ef2cbf0c2c3905c` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
