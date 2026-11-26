# alert-my-flag

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | alert-my-flag |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:52 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/alert-my-flag.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, xss, filter-bypass, javascript |
| 問題URL | https://alpacahack.com/daily/challenges/alert-my-flag |
| METIS run | `7cbe99131da14268ad587baf63213db6` |

## 概要

username をエスケープせずに埋め込む反射型 XSS。username に flag や alert を含むと拒否される。Unicode エスケープによる回避は実ボットで3回とも失敗し、文字列連結と eval で識別子を組み立てる <svg onload> のペイロードを /report に送って flag を得た。

## 解析

web/index.js の GET / は req.query.username を <h1>Hello ${username}!</h1> にそのまま埋め込む。CSP はなく、フィルタは username に部分文字列 flag か alert が含まれるかだけを見る。ページには <script>const flag="${cookie の flag}";</script> があり、flag はトップレベルの const なので window のプロパティにはならないが、同じグローバルスコープから識別子として参照できる。POST /report（username フィールド、毎分3回まで）は puppeteer に http://localhost:PORT/?username=... を開かせ、メッセージが FLAG と一致する alert ダイアログが出ればレスポンス本文として FLAG を返す。

## 解法

ワーカーは識別子の Unicode エスケープを使う <img src=x onerror=\u0061lert(\u0066lag)> を用意していた。インスタンスを起動して metis web request でこの username を POST /report に送ったが、3回とも "Failed..." が返った。原因は確認できていない。次に識別子を文字列から組み立てる方針に切り替え、username=<svg onload="top['al'+'ert'](eval('fl'+'ag'))"> を POST /report に送った。'al'+'ert' と 'fl'+'ag' はどちらも部分文字列検査に引っかからず、top['alert'] でダイアログ関数を取り出し、eval('flag') でトップレベル const の値を読む。このリクエストのレスポンス本文が flag だった。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

部分文字列のブラックリストは、文字列連結とブラケット記法で回避できる。const で宣言されたグローバルは window.flag では読めないが、eval なら同じスコープで識別子として評価される。手元で通るはずの回避策が実ボットで失敗したら、深追いせず表現の異なる別手段に切り替えたほうが早い。

- **識別子の Unicode エスケープでキーワードの部分文字列フィルタを回避する**（web）: JavaScript の識別子は \uXXXX エスケープで書けるため、alert や変数名を部分文字列検査に掛からない形で記述する。
  - 適用条件: 反射型 XSS で、入力の生文字列に対してキーワードの部分文字列検査だけを行っている場合。
- **文字列連結とブラケット記法・eval でキーワードフィルタを回避する**（web）: 関数名は top['al'+'ert'] のようにブラケット記法で、変数は eval('fl'+'ag') のように文字列から評価して取り出す。禁止語がリテラルとして現れない。
  - 適用条件: 反射型 XSS で禁止語の部分文字列検査しかなく、CSP が eval やインラインハンドラを禁じていない場合。トップレベル const は window のプロパティにならないので eval で読む。

## 参考

- https://alpacahack.com/daily/challenges/alert-my-flag

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:52 JST
- 使用アクション数: 14（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, scoped_web_requests ×10）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:52 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 534,395 | `e4a0777ab1602bcd8e507c388d80486dc06e94ad99f076d73a30d629da2e381b` |
| .metis-web/0ac81f377530431da3b727f100a1242d.bin | 392,895 | `28752c7fd03e0e4befcd6d41453179497db3c97be2de04385e5aa080624dddf2` |
| .metis-web/87f5545f15a7427aaebc73dc16c4cf19.bin | 392,895 | `9b9594ffad936802bea049a2ca416c9fd04215aa359e17df497fe4547feab8ea` |
| .metis-web/c8286b63ab6f4031931c27edfa6b3d27.gz | 21,555 | `64fb6206eaf226d75b791b0a68ef420fdc80aededde050d90b32aed70a0a9ef0` |
| .metis-web/27412897f73f454c9b01c8b45b94bcea.gz | 21,555 | `64fb6206eaf226d75b791b0a68ef420fdc80aededde050d90b32aed70a0a9ef0` |
| .metis-web/a6b6cf1dc5664135ac3652dde090e091.bin | 9 | `835313d45b3287766b0f01c64226e0e1a97e5ff15908ccd269a00712590ddaf1` |
| .metis-web/66d65b3579654f2facb5fbf1e8a5d6fa.bin | 9 | `835313d45b3287766b0f01c64226e0e1a97e5ff15908ccd269a00712590ddaf1` |
| .metis-web/11bb31e49ec448e6a9d18249ab77e9aa.bin | 504 | `b800158cc9b8095a7d466a968b9b94c5af53665e78e924fd42d895e862d60a70` |
| .metis-web/a9ba36c5f17044aca5d003c6d32798f2.bin | 9 | `835313d45b3287766b0f01c64226e0e1a97e5ff15908ccd269a00712590ddaf1` |
| .metis-web/57c0c66cbc6547a58c2274b61b5afed2.bin | 9 | `835313d45b3287766b0f01c64226e0e1a97e5ff15908ccd269a00712590ddaf1` |
| .metis-web/5499103a72604adebe7852b0bcea9252.bin | 50 | `46f627148286e703e0afdde9bb39f848494a5ca57cd6ca78b868b582e6e36b31` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
