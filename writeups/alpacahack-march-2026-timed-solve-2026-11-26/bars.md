# bars

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | bars |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:48 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/bars.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, client-side, view-source |
| 問題URL | https://alpacahack.com/daily/challenges/bars |
| METIS run | `e38f64c13f7344ebae251d383ff820eb` |

## 概要

Flask のトップページが flag を HTML の <pre> にそのまま書き出している。JavaScript はキー操作、コピー、右クリックなどを止めるだけなので、レスポンスを直接読めば flag が見える。

## 解析

配布物の web/app.py では / が render_template_string(HTML, flag=FLAG) を返し、HTML には <pre>FLAG: {{ flag }}</pre> がある。インラインスクリプトは contextmenu、キー、ホイール、タッチ、選択、コピー、貼り付けのイベントで preventDefault を呼び、スクロールを戻すだけで、サーバーの応答本文には flag が平文で入っている。

## 解法

インスタンスを起動し、metis web request でトップページを取得した。<pre> 内の FLAG: に続く文字列が flag で、縦棒と l、1、I が長く続く読みにくい文字列なので、目で写さずレスポンスから正規表現で切り出した。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

クライアント側のコピー防止スクリプトは、すでに HTML として送られたデータを守らない。生のレスポンスを読めば足りる。紛らわしい文字が並ぶ値は目視で写さずプログラムで抜き出す。

- **クライアント側のコピー防止を無視して生のレスポンスを読む**（web）: JavaScript で選択やコピーを禁止していても、値がサーバー応答に入っていれば curl などで HTML をそのまま取得すれば読める。
  - 適用条件: 表示はされるがブラウザ上で操作できないよう妨害されている値。応答本文に含まれていることをソースで確認できる場合。

## 参考

- https://alpacahack.com/daily/challenges/bars

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:48 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, scoped_web_requests ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:48 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 534,535 | `580b34df856b17b9df01d56dc2cb25bd8c74324a1641b4cc7198c8516048131c` |
| .metis-web/565b8bdb3bbd4673981696665032dc3d.bin | 393,061 | `03b5eb5403cb52fec43b597b94b26af0b61d888f6d32753ae9f6321999dbc90c` |
| .metis-web/3357ff2d8f55426084d6042f5adf0d0f.bin | 393,061 | `5e53ef0f143a63edf37b6c7dba91a1083ffdf8aafca879eecbee9aefb51bdfc8` |
| .metis-web/fcda87da8e4344dcb51ba77ca5f00db4.gz | 1,309 | `92d2ba71f2e597042f4e1113a6f5a97f12e3be8e02aeea35962e1e16f4eedfae` |
| .metis-web/5e9f8e1fb6cc4e5484d9c6a8674ee14e.bin | 2,472 | `19ab01edddce1cf37244e5d91b5269f6c42c7c411afc2b7f3b514541b272e381` |
| .metis-web/32f87bef9b0f438bb6ae4844d0483418.bin | 2,472 | `19ab01edddce1cf37244e5d91b5269f6c42c7c411afc2b7f3b514541b272e381` |
| .metis-web/2d93bce9745d455997feae76a96d318f.bin | 2,472 | `19ab01edddce1cf37244e5d91b5269f6c42c7c411afc2b7f3b514541b272e381` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
