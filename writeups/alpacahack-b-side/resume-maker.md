# Resume Maker

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | resume-maker |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/resume-maker.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | php, unserialize, pop-chain, error-leak |
| 問題URL | https://alpacahack.com/daily-bside/challenges/resume-maker |
| METIS run | `0eeaf117e1cd4188808c45ca45a85cd9` |

## 概要

PHP の unserialize にユーザーの値をそのまま渡している。Icon の path に別の Icon を入れると、内側がフラグを base64 にした文字列になり、外側の file_get_contents の警告にそのまま表示される。

## 解法

User の iconType を Icon(path=Icon(path='/../../../../flag.txt')) にしたシリアライズ値を serialized として POST した。内側の __toString が data:image/png;base64,<flag> を返し、外側の file_get_contents が失敗して警告にパスごと表示された。

## 使用したスクリプト

- [resume-maker-batch.json](files/resume-maker/resume-maker-batch.json)

## 学び・再利用できる手法

- **入れ子の __toString と警告メッセージでファイル内容を漏らす**（web）: オブジェクトを別のオブジェクトのプロパティに入れると、__toString が連鎖して呼ばれる。内側で読んだ内容が外側のファイル名になれば、失敗時の警告に内容が出る。
  - 適用条件: unserialize に任意の値を渡せ、__toString でファイルを読むクラスがあり、display_errors が有効

## 参考

- https://alpacahack.com/daily-bside/challenges/resume-maker

## METISの記録

- 期間: 2026-11-29 08:50 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,745 | `d527f1c5a4c47f7c633cb66f99569ee0d89e96f0f391f311322de0e60f33a0cd` |
| 01-00-resume-maker.tar.gz | 24,592 | `3bd8fb5c885d971b0034050dc4530ddf9035baee99516f8d38e70662d751b23d` |
| .metis-web/12d49c8ee3454af5a7c63ae2f607dabf.bin | 498 | `c28e76ebe1b873ae76d478b6c7940badfb856cb88e3f4cdee465925a83dbb1f8` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
