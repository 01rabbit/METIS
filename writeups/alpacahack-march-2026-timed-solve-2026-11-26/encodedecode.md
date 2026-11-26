# encodedecode

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | encodedecode |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:20 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/encodedecode.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, encoding, iso-2022-jp, python |
| 問題URL | https://alpacahack.com/daily/challenges/encodedecode |
| METIS run | `8172245158114720bc6306ae2ca59b13` |

## 概要

ASCII の text が text.encode(enc).decode(enc) で元に戻らないと flag が出る。ESC $ B を iso2022_jp で往復させると、デコード時に文字集合の切替指示として消費されて空文字列になり、flag が表示された。

## 解析

server.py は ASCII の text と任意の encoding 名を受け取り、text == text.encode(encoding).decode(encoding) が偽になると flag を出す。ISO-2022-JP 系のコーデックはエスケープシーケンスを状態遷移として扱う。ASCII だけでできた \x1b$B を iso2022_jp でエンコードすると同じバイト列のままだが、デコードでは JIS X 0208 への切替指示として消費され、結果は空文字列になる。isascii() も通る。代案として \x1b(J~ は JIS X 0201 Roman で ~ がオーバーラインに化ける。

## 解法

生の ESC バイト 0x1b に $B と改行、続けて iso2022_jp と改行を並べた encodedecode.in を用意した。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。往復一致が崩れて flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [encodedecode_solve.py](files/encodedecode/encodedecode_solve.py)
- [encodedecode.in](files/encodedecode/encodedecode.in)
- [sendfile.py](files/encodedecode/sendfile.py)

## 学び・再利用できる手法

ISO-2022 系のような状態を持つコーデックは ASCII のエスケープシーケンスを切替指示として飲み込むので、ASCII だけの入力でも encode/decode の往復で元に戻るとは限らない。

- **状態を持つコーデックで ASCII 入力の往復一致を崩す**（misc）: ISO-2022-JP 系ではエスケープシーケンス（ESC $ B など）が文字集合の切替として解釈され、デコード結果から消えたり後続の文字が別字に化けたりする。
  - 適用条件: 入力が ASCII に制限され、利用者がコーデック名を選べ、encode/decode の往復一致を検査している場合。

## 参考

- https://alpacahack.com/daily/challenges/encodedecode

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:20 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:20 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 394,728 | `5059eeb9e63573cb33b9caeb489717727d61357800cad51d88bccd4d68cecdec` |
| 01-00-server.py | 354 | `57811484d8d610375b11e02127c53a67f804f2edc1d394d9c206f58396636fae` |
| .metis-remote/2f7a437c9d2f4f22a93df93f54deef63.recv | 95 | `64feda7327d072737b66c336e80adcb6d4bba2227829c27aad99c57cab5b45f2` |

### 接続先

- 34.170.146.252:54312

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
