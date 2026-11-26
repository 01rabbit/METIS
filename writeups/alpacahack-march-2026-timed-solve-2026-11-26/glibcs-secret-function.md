# glibcs-secret-function

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | glibcs-secret-function |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:15 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/glibcs-secret-function.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, glibc, memfrob, xor |
| 問題URL | https://alpacahack.com/daily/challenges/glibcs-secret-function |
| METIS run | `85605d7aad81421d8c6ad640cccb69ff` |

## 概要

main.c は入力に glibc の memfrob（各バイトを 42 で XOR する関数）を掛けて定数配列 expected と比べるだけなので、expected を 42 で XOR し直して flag を得た。

## 解析

配布物は x86_64 の ELF と main.c。scanf("%111s") で読み、strlen が97のときだけ work にコピーして memfrob(work, len) を適用し、memcmp(work, expected, 97) で比べる。memfrob は可逆で、各バイトを 0x2a と XOR するだけ。expected 中の 0 は XOR 後に '*' になるが、scanf の %s で問題なく読める。

## 解法

bytes(b ^ 42 for b in expected) で97バイトの入力を復元した。これに改行を付けて metis sandbox run（ネットワークなし、qemu-x86_64）で配布バイナリの標準入力に渡すと、exit 0 で Correct! と flag が出た。オフラインで確定していたので、Daybreak は候補の提出だけを行った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

glibc の memfrob は XOR 42 の固定変換で暗号ではない。同じく glibc 独自の strfry は文字列をランダムに並べ替える関数で、どちらも見かけたら仕様を確かめる。

- **memfrob の固定 XOR を逆算して比較対象を復元する**（rev）: glibc の memfrob は各バイトを 0x2a と XOR する自己逆な変換なので、比較対象の定数に同じ XOR を掛ければ正しい入力が出る。
  - 適用条件: 入力を memfrob などの固定変換にかけて定数配列と memcmp するだけのチェッカー。

## 参考

- https://alpacahack.com/daily/challenges/glibcs-secret-function

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:15 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:15 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,505 | `9867c685fc8f830de35316ec123f11a0ead25e001343b282f778e328634a3386` |
| 01-00-glibcs-secret-function.tar.gz | 3,385 | `7ef0c77e3ad551a0d1bf59b28787211f597fb9f13648220c7d807c2a5682daef` |
| .metis-derived/f32ab1006a174453a2f4c8daeb682d03.bin | 20,480 | `92684a1bd33078393632e1ef9e78c892c497206f3c1835b7245d2220f99f37c3` |
| .metis-derived/86ce342aa79545439d668ed11f9660da.bin | 16,312 | `c051694aa0f7078ee017c87b8f926135548afb772417818c94292747f22da213` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
