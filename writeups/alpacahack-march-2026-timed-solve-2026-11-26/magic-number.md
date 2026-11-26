# magic-number

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | magic-number |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:24 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/magic-number.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, python, template-injection, jail |
| 問題URL | https://alpacahack.com/daily/challenges/magic-number |
| METIS run | `2474a1f79a9c45209115ede5e88936e2` |

## 概要

server.py はユーザーのペイロードをテンプレートに差し込んだ後で /*flag*/ を FLAG に置換する。ペイロード自体に /*flag*/ を書けばそれも置換されるので、print("/*flag*/") を送るだけで flag が表示された。

## 解析

テンプレートは magic = /*code*/ の後に、magic が131ビットの定数と等しければ print("/*flag*/")、そうでなければ print("bye") という形をしている。組み立ては code.replace('/*code*/', payload).replace('/*flag*/', FLAG) で、builtins は print だけにして exec する。2回目の replace はペイロード部分にも及ぶ。20文字以内でこの131ビットの数を作るのは難しそうだった（小さな累乗ではなく、float で正確に表せず、簡単な Pollard rho でも分解できなかった）。

## 解法

17文字の print("/*flag*/") に改行を付けた magic-number.in を送った。サーバーでは magic = print(<FLAG>) が実行され、flag の後に bye が出る。ワーカーは metis sandbox で compose.yaml のダミー FLAG を使い、このペイロードでダミーの flag が出ることと、対照の入力 0 では bye だけになることを確かめていた。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [magic-number.in](files/magic-number/magic-number.in)
- [sendfile.py](files/magic-number/sendfile.py)

## 学び・再利用できる手法

テンプレートを str.replace の連鎖で埋める処理では、利用者の入力に後段のプレースホルダを書けば、後段の置換で展開される。

- **置換の連鎖で後段のプレースホルダを入力に紛れ込ませる**（misc）: テンプレートを replace の順に埋める処理では、先に差し込まれた入力も後段の置換対象になる。入力に後段のプレースホルダを書けば、秘密値などがそこに展開される。
  - 適用条件: 利用者の入力を差し込んだ後に、別のプレースホルダを秘密値で置換している場合。

## 参考

- https://alpacahack.com/daily/challenges/magic-number

## METISの記録

- 期間: 2026-11-26 17:09 JST 〜 2026-11-26 17:24 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:24 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,855 | `f9506a8bb2b36ecbe5a2602ad7a2cfc688d8bdad8702dd5276d35286ec26e3f0` |
| 01-00-magic-number.tar.gz | 735 | `0dad66d1048a0f10d7a78bdeff050cf56708488ac19128d8b45e29000fce6ea2` |
| .metis-derived/1b1322d8055f471da2b2609eb180ae1d.bin | 10,240 | `c26a572accbd36fad4ea3f37a6ec9113547deedee699107841e6654a6be62f08` |
| .metis-derived/e4ec3a0be9cc47f4b8dca1c6648419d1.bin | 411 | `9581816ed7cae4aefa2c4b0dba14e05ff1889c6a7a5ea23d987efce616621e35` |
| .metis-remote/9b24229fbc5044bbabf84ae9197b04ee.recv | 68 | `d7fdf222c7e451a1302a33b5c16d5ddf3fd876578a3e11659dfe3243e246079b` |

### 接続先

- 34.170.146.252:5212

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
