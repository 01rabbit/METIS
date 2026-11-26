# flag-txt

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | flag-txt |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:56 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/flag-txt.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, http-range, binary-search, fuse |
| 問題URL | https://alpacahack.com/daily/challenges/flag-txt |
| METIS run | `eb43760feebd4ea880b23374ad480708` |

## 概要

サイズが 0x7FFFFFFFFFFFFFFF の FUSE 上の flag.txt を nginx が配信し、flag は秘密のオフセットに置かれている。HTTP Range で1バイトずつ読み、手前の '.' が続くかどうかで二分探索して63回でオフセットを特定し、そこから flag を読んだ。

## 解析

source.tar.gz には fuse-python の server.py、Dockerfile、nginx の default.conf（ポート1337、limit_rate 4k、attachment ヘッダ）、compose.yaml が入っている。flag.txt の中身は 'Flag is ' の後に秘密のオフセット（16進の環境変数）まで '.' が続き、そこに FLAG、以降は EOF まで '!' が並ぶ。全体のダウンロードは不可能だが、nginx の静的ファイル配信は Range ヘッダに応じ、FUSE の read() は任意のオフセットを返す。

## 解法

インスタンスの flag.txt は https://flag-txt.chal.alp4ca.com/flag.txt で配信されていた。flagtxt.py から metis web request に Range: bytes=p-p を付けて1バイトずつ読み、その値が '.' ならオフセットは p より後、そうでなければ p 以前として [8, ファイルサイズ) を二分探索した。63回の Range リクエストでオフセットが決まり、そこから512バイトを読んで末尾の '!' を除いたものが flag だった。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [flag-txt-solver.py](files/flag-txt/flag-txt-solver.py)
- [flagtxt.py](files/flag-txt/flagtxt.py)

## 学び・再利用できる手法

巨大なファイルや終わりのない出力では、部分読み（HTTP Range など）と、位置に対して単調に変わる判定を探す。両方そろえば二分探索で対数回の読み出しに収まる。

- **HTTP Range の1バイト読みでファイル内の境界を二分探索する**（misc）: Range: bytes=p-p で任意位置の1バイトを取り、その値が境界の前後で単調に変わるなら二分探索で境界位置を求める。2^63 規模のファイルでも約63回で済む。
  - 適用条件: 配信サーバーが Range に応じ、ファイル全体は大きすぎて取得できず、目的のデータの前後が埋め草で区別できる場合。

## 参考

- https://alpacahack.com/daily/challenges/flag-txt

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:56 JST
- 使用アクション数: 70（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, scoped_web_requests ×65）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:56 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 398,904 | `c3678fbd814fa3e6fd11dc60188bd54c1f8e480fd26157af7ea88cdc0d75f08f` |
| 01-00-source.tar.gz | 1,551 | `2676783005df06c6622dbd28443b3448b569ad644e5e53382275824eb7483cfc` |
| .metis-web/334d3c433e6940e39b8c0df9b63dfec5.txt | 64 | `23f515f7f1299b3ba44c5879721402b0d43c0ec0e74db0908c9713a13f03428d` |
| .metis-web/ce1447cd95f94d51b462e5b83169bb98.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/486b37af70444b92ba7cdf7cb99795df.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/648831e196b046bbb61b2e98e0839a85.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/578350327c054d5abd92faf280c7de3d.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/f8dbbea6df3c4dcf8ed16c6ab3937fbd.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/e98af5a5f4fb4ad69cab9e3deb75cbcd.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/12121839254a4fd6b445c5528dd6a3c7.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/cdd4f0269b394cffa9c081a9062ac4aa.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/5d92292714a44159bac5d46762290514.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/6722318e7ad94908839b1260aed6a2ae.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/c2f1fe9595384916ac7e419b81b90c0c.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/01b1f0dab49642318d5f16c806ee7990.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/3df351dfbaea4fa5a7d13007de164295.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/c83e6ebe82d74ccfa6db2a0911733a7b.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/a0799f1e514a49a2a994da515a2efe0f.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/91ba34289f2848ad8d129ebafcdde75b.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/878e3c784e384e19a0385859ac5eee7f.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/9e2bb009c85e47f48065423e409caf3a.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/62718070001044d4ae7c20e30b945139.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/a304c0fd08034da0b5c94e3409904c51.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/4cad0a0fe7d5453b8ebef707adf18c8d.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/9481506ed8b7460caf5b71e30d97d27f.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/d2e805c70b954ebda1668e3f5d3e810b.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/6ecf57812a174dd3bb3028042c463542.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/f6fe4aba4a1e44f5a98c2cc6a3ff1960.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/12bac55148a54ed3a6632db8abd79c69.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/074728e38888407fbc7f4839c904e486.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/be84479d6d5f4adc82dcc19f6dea618e.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/fdbd54b3de414e12bce7581531ff12e2.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/438f860d4d0a4316b7334538a437cc56.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/fca5cebc17684016bed436fe36c31d80.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/f0faef27db5449a19dd8d3fd60ec375c.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/be228bccec2c462bbf54fd222b691731.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/7dd38fe65db24f178842f4428cae690e.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/dbb29c60dc294becb8dcf00b52a5d19a.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/de326862be074dafbad95021a0210395.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/14466d5eb9b24ce4be44e2bb6087402f.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/969604f9f48945d5bddb700743abcd1b.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/18c22e11642c40e5becac0aa5962b92a.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/e008dd8c28af453c83da60004ab2f4a9.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/287c24aa7d254517b06c520df46cb920.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/d4995ce3eae34e008d14fe1561476c92.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/6f25ce08ad5d4501bf9d7f5f12450846.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/19a7d52ce8754939a85aa93486d71dbb.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/735641a3cde4435ab0a3d65f4c85a844.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/e9e069482ff649edac65d46ab59634df.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/41ad12189aef4847b8dabe5e3dc9cab0.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/db3ed6760dc04c61a8702ce3bcde646f.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/13957ba814114183bc9dde23966048ca.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/d36ab5e72df34b8f99ca747ef003c310.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/cb03c73acb054baf9b1b0a25fca45dbd.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/3b8527ae0585419d8b8f03afb9e19ecc.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/375030e128894a2fbc37ef8f331570ec.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/dff57fe3b4c84b5193b8b5725bdd1ceb.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/eb028871a4234ddca60603a0304dcd51.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/d02f2fbfc2854be2aeb20d8e4a3ff75a.txt | 1 | `bb7208bc9b5d7c04f1236a82a0093a5e33f40423d5ba8d4266f7092c3ba43b62` |
| .metis-web/a273f49dab854f1da6f5e14e87473e77.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/a98b045e14854f14b5b3f1f6f77b54b8.txt | 1 | `8254c329a92850f6d539dd376f4816ee2764517da5e0235514af433164480d7a` |
| .metis-web/c83a13ce79b34e3187ff72c02cee7ffb.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/3a583e6a31704d9b8a57012cea8776c8.txt | 1 | `acac86c0e609ca906f632b0e2dacccb2b77d22b0621f20ebece1a4835b93f6f0` |
| .metis-web/1e83c7bdcc1048b08d19d712f123e2fd.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/ca6f792faa31428985229260df225615.txt | 1 | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |
| .metis-web/c5359c364cb14091b69b2a9e190bd468.txt | 1 | `559aead08264d5795d3909718cdd05abd49572e84fe55590eef31a88a08fdffd` |
| .metis-web/16f634d7532449639071efcc64b25b9f.txt | 512 | `19ea6c8110f7f818366bf5f04f3638367f7fc11c69f43347396575a44d19032c` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
