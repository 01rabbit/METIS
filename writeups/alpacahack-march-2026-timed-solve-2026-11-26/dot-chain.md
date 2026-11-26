# dot-chain

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | dot-chain |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:26 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/dot-chain.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, jail, javascript, tagged-template |
| 問題URL | https://alpacahack.com/daily/challenges/dot-chain |
| METIS run | `dfc80fd2ee974bb9819db5654b8fa427` |

## 概要

入力が /^[.0-9A-z]+$/ に一致すれば eval する Node.js の jail。A-z の範囲にバッククォートとバックスラッシュが含まれるので、Function のタグ付きテンプレートと \x28/\x29 エスケープで括弧を作り、環境変数 FLAG を出力させた。

## 解析

jail.js は readline で1行を読み、/^[.0-9A-z]+$/ に一致すれば eval する。FLAG は環境変数にあり、socat の exec に stderr 指定があるので標準出力と標準エラーの両方が接続先に返る。A-z（0x41〜0x7A）には [ \ ] ^ _ ` も入るため、括弧や空白は使えないがバッククォートとバックスラッシュは使える。タグ付きテンプレートなら括弧なしで関数を呼べる。Function`本体` は strings 配列を文字列化したもの（cooked 値）を本体として関数を作り、cooked 値では \x28 が ( に、\x29 が ) になる。

## 解法

送った1行は Function`console.log\x28process.env.FLAG\x29``` で、末尾はバッククォート3つになる。1つ目が本体のテンプレートを閉じ、続く2つが空のテンプレート `` で、これが作った関数を呼び出す。最初は末尾のバッククォートを2つにして送ったところ、閉じられないテンプレートが残って SyntaxError になった。3つに直した dot-chain.in を送り直すと flag が出力された。送信は 問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。事前に dot-chain-check.js で正規表現に一致することと、ダミーの FLAG で値が出ることを確かめている（問題プログラムそのものは実行していない）。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [dot-chain-check.js](files/dot-chain/dot-chain-check.js)
- [dot-chain.in](files/dot-chain/dot-chain.in)
- [sendfile.py](files/dot-chain/sendfile.py)

## 学び・再利用できる手法

文字クラス A-z は英字だけでなく [ \ ] ^ _ ` を含む。バッククォートが通る JavaScript の jail では、タグ付きテンプレートで括弧なしの関数呼び出しができる。テンプレートを入れ子で並べるときは、閉じと呼び出しのバッククォートの数を手元の構文チェックで確かめてから送る。

- **Function のタグ付きテンプレートで括弧なしに任意コードを実行する**（misc）: Function`本体` で関数を作り、続く `` で呼ぶ。本体の cooked 値では \xNN エスケープが展開されるので、括弧などの禁止文字を16進エスケープで書ける。
  - 適用条件: JavaScript の eval jail で括弧や空白が禁止され、バッククォートとバックスラッシュが使える場合。
- **文字クラスの範囲指定 A-z に記号が含まれることを突く**（misc）: A-z は 0x41〜0x7A を意味し、大文字と小文字の間の [ \ ] ^ _ ` を含む。許可文字の正規表現を ASCII 表で確かめると、意図外の記号が使えることがある。
  - 適用条件: 入力フィルタが [A-z] のような範囲指定で書かれている場合。

## 参考

- https://alpacahack.com/daily/challenges/dot-chain

## METISの記録

- 期間: 2026-11-26 17:04 JST 〜 2026-11-26 17:26 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:26 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,734 | `45ece521f05f9f8b1bb514a268f7c9374ed46c805d3571c33265716774dc85ba` |
| 01-00-dot-chain.tar.gz | 663 | `010e3942c12f4a571b90b1912433b527ce2b725bcdb3f5e0c31522aebb01dcb1` |
| .metis-remote/21868d14991a40e2b7ad05a737e9ab73.recv | 281 | `0b89bf9b9e5d244e9f137745fd87dd8bd75de52e959cb8678dab54515aacfdcd` |
| .metis-remote/a9f3559d892246d6a0729c4f8879be79.recv | 36 | `e848701e3e73412f6461d11eadb96ac8714758541fbaf01bf5599fcd59888c54` |

### 接続先

- 34.170.146.252:45792

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
