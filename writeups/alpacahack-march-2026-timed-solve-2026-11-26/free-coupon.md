# free-coupon

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | free-coupon |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:58 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/free-coupon.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, race-condition, toctou, http-pipelining, express |
| 問題URL | https://alpacahack.com/daily/challenges/free-coupon |
| METIS run | `cc1c0e8c3b924ac9a0e70a3b8772273a` |

## 概要

/redeem は redeemed を読んでから更新するまでに約2秒の await があり、同じ sid で並行に叩くと何度でも10ずつ加算される。METIS の web request は並列にできなかったため、1本の TCP 接続に GET /redeem を5本パイプライン送信して残高を30以上にし、/buy で flag を得た。

## 解析

配布物の web/index.js（Express 5）では、セッションは cookie sid ごとにメモリ上の Map に {redeemed:false, balance:0} を持つ。/buy は balance >= 30 で FLAG を返す。/redeem は先頭で redeemed を読み、sleep(1000) の後にその古い値で判定し、さらに sleep(1000) してからその時点の balance を読み直して {redeemed:true, balance: balance+10} で上書きする。確認から更新までの間に await が挟まる TOCTOU 型の競合で、並行リクエストはどれも redeemed=false を見る。balance は最後に読み直すので、加算は10、20、30と積み上がる。

## 解法

最初は metis web request を同じ run で並列に呼んで競合させようとしたが、METIS が run 単位で操作を直列化し、2本目以降は "invalid transition: executing -> executing" で拒否された。そこで HTTP/1.1 のパイプラインに切り替えた。fc_pipe.py は1本の TCP 接続の上で GET / を送って新しい sid を受け取り、同じ接続で Cookie にその sid を付けた GET /redeem を5本まとめて書き込む。Node/Express はパイプラインされたリクエストを順に読み込んで非同期ハンドラを並行に進めるので、5本とも sleep の間に重なる。応答がそろってから GET /buy を送ると flag が返った。これを metis remote pipe で実行している。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [free-coupon-solve.py](files/free-coupon/free-coupon-solve.py)
- [fc_pipe.py](files/free-coupon/fc_pipe.py)

## 学び・再利用できる手法

await の前に読んだ状態を await の後で判定に使うハンドラは競合を疑う。クライアント側で並列リクエストが使えなくても、HTTP/1.1 のパイプラインで1接続に複数のリクエストを詰めれば、非同期サーバーでは処理が重なる。

- **await を挟む確認と更新の競合（TOCTOU）で一度きりの処理を重複させる**（web）: 状態を読んでから await を挟んで判定・更新するハンドラに同じセッションで並行リクエストを送ると、全部が古い状態を見て処理を通過する。
  - 適用条件: Node.js などの非同期サーバーで、セッション状態の確認と更新の間に sleep や I/O 待ちがあり、ロックがない場合。
- **HTTP/1.1 パイプラインで1接続から並行リクエストを作る**（web）: 1本の TCP 接続に複数のリクエストを応答を待たずに書き込む。Node/Express は読み込んだリクエストのハンドラを非同期に並行して進めるので、競合状態を起こせる。
  - 適用条件: 並列の HTTP クライアントが使えない、またはツールが操作を直列化する環境で、生の TCP 送受信はできる場合。セッション cookie は同じ接続で取得してもよい。

## 参考

- https://alpacahack.com/daily/challenges/free-coupon

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:58 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, remote_service_solver_pipe ×2, scoped_web_requests ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:58 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 396,487 | `360fec924c01c57e74d14ee2fcd963507812e225fab691686f285e99fd8446a3` |
| 01-00-free-coupon.tar.gz | 9,079 | `5a22c77643ac6b32b8c474e423f692b93da1e6d7d5801b8a67c85a2e44995df9` |
| .metis-web/21305a9223064070a70ecee527bf0e7f.bin | 164 | `b04694e542bc1577bdea52a0d724399258193db6c23cc109503b2bec349fa8b2` |
| .metis-web/2bc4a260a32f41ef9afdc818b84b61cb.bin | 243 | `02abe59b1a975a4a849a539c56a5d98dffd5e8c8f0f78ea47400c0e56ee147dd` |
| .metis-web/d548f986381a403894e446a300e63a27.bin | 65 | `1b184387b94a79dee28831a7a1e88bc555b7c424c83d622d1a9a2023b86e25dd` |
| .metis-remote/7efa44667c3d423bba584f87fad25329.recv | 1,610 | `18ba97b4269158d1e67b44181d8299e897d4aff70208a6bc7b00519228132939` |
| .metis-remote/dbb81d921d394a30aaad9996b91956d8.recv | 2,917 | `5c0a5fe0b22b0c53a1d8b2e45f664f2b54ab2253f74d7c01e2f509717f754c4e` |

### 接続先

- 34.170.146.252:51370

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
