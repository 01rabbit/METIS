# Camelid Match

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | camelid-match |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:30 JST） |
| Flag | `⟦answer:alpacahack-daily/camelid-match.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, mpc, five-card-trick, enumeration |
| 問題URL | https://alpacahack.com/daily/challenges/camelid-match |
| METIS run | `f0620acbd3ac4df39b14bbcc6735f325` |

## 概要

Five-Card Trick風の5枚カード列が循環シフトされて出力される。シフトに依存しない不変量（2枚の♧が循環で隣接するか）でa AND bを判定し、10問に答える。

## 解析

s = enc(a)+♡+enc(b) の先頭2文字を入れ替えた5枚を回転しただけなので、(a,b,k)の全20通りを列挙すると10種類の出力に分かれ、a&b=1となるのは♧が循環で隣接する5通りのみ。回転は情報を隠さず、出力文字列からANDが一意に決まる。

## 解法

chall.pyと同じ生成を全列挙してdict {出力:a&b} を作り、'Open cards:'の行を引いてy/nを返す。衝突が無いこと(各出力で集合サイズ1)を確認。10問連続で回答するとFLAGが表示される。

## 使用したスクリプト

- [camelid-match-solver.py](files/camelid-matc/camelid-match-solver.py)

## 学び・再利用できる手法

- シフト等の対称操作しか無い場合は全入力を列挙して出力の一意性を確認する
- カード型プロトコルは実装上の並べ替えが不十分だとANDが漏れる

- **全入力列挙による判別テーブル**（crypto）: 秘密ビットと乱数シフトの全組み合わせを列挙し、出力から秘密関数値が一意に決まるかを確認してテーブル化する。
  - 適用条件: 乱数空間が小さく出力が観測可能

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:30 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:30 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,822 | `1005694fc1fb19daef89315cf7229507339cc6046755e846da2fbbdd521b26db` |
| 01-00-camelid-match.tar.gz | 1,012 | `a0bbb3706c94306c204f0f7bc16a8a9141d8165dea5f30cb117aeb3cede6c784` |
| .metis-derived/34b70e5223b747e4955f4c6b4e25141f.bin | 10,240 | `cb0807a1ef15a53d644f84594f4d4df17af2d06482a7db4195270117c50d0dcb` |
| .metis-remote/3e71a12326004b11bb3ecc69decacbbd.recv | 143 | `05c8b8e5af99cee662f6a4deb4d4c83a7ee760825f143a27184b8fc8951fa125` |
| .metis-derived/afc817dc155d4d9a8b435fb6405423e4.bin | 10,240 | `cb0807a1ef15a53d644f84594f4d4df17af2d06482a7db4195270117c50d0dcb` |
| .metis-remote/eec674a204c349fdac8fe29b366beab5.recv | 763 | `6213a2560fd6c7d49298a7a63e86b8ad7a4b42c2a2e87919f5c9b8290fc7aa7a` |

### 接続先

- 34.170.146.252:57142

<sub>METIS writeup — 更新: 2026-11-23 20:30 JST</sub>
