# guessjs

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | guessjs |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:21 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/guessjs.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, jail, javascript, function-constructor |
| 問題URL | https://alpacahack.com/daily/challenges/guessjs |
| METIS run | `799a539276f24bcdac93d0374d55a4d5` |

## 概要

入力が Function() の仮引数リストに入る。第2引数のデフォルト値式で、ランダムな16文字のグローバル変数を 1337 に書き換えてから本体を走らせ、flag を返させた。

## 解析

guess.js は小文字16文字の SECRET を作って globalThis.<SECRET>=0 を設定し、1行の入力 guess で Function(guess, 'if (<SECRET> === 1337) return process.env.FLAG; else return "Failed..."')(1337) を実行する。Function の第1引数は仮引数リストそのものなので、デフォルト値の式を書けば本体より先に任意のコードが動く。呼び出し時の第1引数には 1337 が入るため、デフォルト値は第2引数に置く必要がある。SECRET は列挙可能なグローバルプロパティなので、Object.keys(globalThis) から /^[a-z]{16}$/ で探せる。

## 解法

送った1行は a,b=Object.keys(globalThis).filter(k=>/^[a-z]{16}$/.test(k)).map(k=>globalThis[k]=1337) で、guessjs.in に保存してある。ワーカーは同じロジックの harness.js で2回とも成功することを確かめていた。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。'> ' のプロンプトに入力が渡ると flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [payload.txt](files/guessjs/payload.txt)
- [harness.js](files/guessjs/harness.js)
- [guessjs.in](files/guessjs/guessjs.in)
- [sendfile.py](files/guessjs/sendfile.py)

## 学び・再利用できる手法

new Function(params, body) の params に信頼できない文字列を渡すと、デフォルト引数の式を通じてコード実行になる。

- **Function コンストラクタの仮引数のデフォルト値でコードを実行する**（misc）: Function(params, body) の params はそのまま仮引数リストとして解釈されるので、デフォルト値の式に任意のコードを書ける。呼び出し時に値が渡らない位置の引数に置く。
  - 適用条件: 利用者の入力が Function の仮引数リストに入る場合。グローバル変数の書き換えや列挙と組み合わせて本体の判定を通す。

## 参考

- https://alpacahack.com/daily/challenges/guessjs

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:21 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:21 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,778 | `021c5bc26f0ec8de3cc0023efa2adf207bef25a2399a1d56619f2d256fa3c7ee` |
| 01-00-guessjs.tar.gz | 874 | `d0f1e68ea4cd8816e5230f7f07c4358afd8836bb196b52545f35b032568f814d` |
| .metis-remote/5f481cbd118340a699a3969046dfaef6.recv | 40 | `536dca702cb2ea658bc93055a48de32303692a480c1cb20051f619c8a55fb56a` |

### 接続先

- 34.170.146.252:49878

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
