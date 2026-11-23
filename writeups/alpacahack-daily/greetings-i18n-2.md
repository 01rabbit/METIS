# Greetings i18n 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | greetings-i18n-2 |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 22:37 JST） |
| Flag | `⟦answer:alpacahack-daily/greetings-i18n-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, format-string, flask |
| 問題URL | https://alpacahack.com/daily/challenges/greetings-i18n-2 |
| METIS run | `a87550987e0e4a69aff9cf3c95e5d952` |

## 概要

Flask アプリが GET の form body の custom-* をそのまま str.format のテンプレートに使う。format string injection で例外の traceback から check 関数の __code__ を読み、バイトコードを逆算して flag を復元した。

## 解析

request.form は GET でも urlencoded body をパースする。custom-hello に {x} を入れて KeyError を発生させ、except 節の custom-error テンプレート {err} に例外が渡る。err.__traceback__.tb_frame.f_globals[check] で check 関数に到達でき、__code__.co_consts や __globals__ に flag が含まれる(リモートの check は異なる)。 実際の co_consts には flag は平文で入っておらず、長さ 50、input[::3] と input[::-3] の比較文字列、残り16文字を (7*a ^ 5*b ^ (3*c+23)) %256 で検査する bytes 定数が入っていた。

## 解法

1. GET /?username=a に body `custom-hello={x}&custom-error={err.__traceback__.tb_frame.f_globals[check].__code__.co_consts}` を送り、500 のエラー文から定数を読む。同様に co_names と co_code も取得する。
2. 取得した co_code を手元の Python 3.14 で CodeType.replace に入れ、dis.dis で逆アセンブルする（実行はしない）。
3. 検査は len==50、s[::3]==A、s[::-3]==B、各 i<16 で (7*s[3i] ^ 5*s[3i+1] ^ (3*s[3i+2]+23)) %256 == T[i]。
4. A と B で 3i と 3i+1 の位置が埋まるので、s[3i+2] = ((T[i]^7a^5b)-23) * inv(3) mod 256 で残りを求める。
5. 復元した文字列を POST /check に送り、That's the correct flag! を確認してから提出した。

## 使用したスクリプト

- [greetings-i18n-2-solver.py](files/greetings-i1/greetings-i18n-2-solver.py)

## 学び・再利用できる手法

- ユーザ入力をテンプレートに使う str.format は属性辿りで任意オブジェクトに到達する
- 例外オブジェクトから traceback -> frame -> f_globals で関数や秘密に届く
- format injection で読めるのは属性までだが、__code__ の co_code を取れば手元の同一バージョン Python の dis で検査ロジックを完全に復元できる

- **str.format injection via exception traceback**（web）: format テンプレートに渡される例外から __traceback__.tb_frame.f_globals を辿り関数の code/globals を読む
  - 適用条件: ユーザ制御のテンプレートに .format(err=e) が使われる
- **漏えいした co_code を同一バージョンの dis で逆アセンブルし検査を逆算**（rev）: リモートの関数から co_code・co_consts・co_names を読み出せる場合、手元の同一マイナーバージョンの Python で code.replace(...) に詰めて dis.dis する。実行せずに検査ロジックを読み、線形・モジュラな検査なら逆関数で入力を求める。
  - 適用条件: 属性参照で関数の __code__ を読める（format string injection 等）。リモートの Python バージョンが分かる

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 22:37 JST
- 使用アクション数: 17（official_flag_submission_browser ×1, read_only_artifact_analysis ×11, scoped_web_requests ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 22:37 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,758 | `461a3f48490d4dc1f74f72e836a2e03efdc8f0c98a1c6b67db60a998ce47faf2` |
| 01-00-greetings-i18n-2.tar.gz | 1,268 | `e2dcc7c780d0de7d882fe7e0077187ad77fca860cafc1ae2197f2c1a2a00165c` |
| .metis-derived/aef9257a13ce4b26a89cb76a9ceba9f0.bin | 10,240 | `d5aa7a2a805589df5b20bd73f46786240520b7546528cdbf31621ea46905cee3` |
| .metis-derived/dce9a873ece64bec9dd9fd510dfadb80.bin | 10,240 | `d5aa7a2a805589df5b20bd73f46786240520b7546528cdbf31621ea46905cee3` |
| .metis-web/bbfccbb9e9794b50bc2721ec3dce98fe.bin | 147 | `ce2a7d128e00d37c03f85320690359091a102b8cfd890442a208f1ae3e104eb0` |
| .metis-web/14077dcc53374168a9192a47068753c3.bin | 32 | `76847966cf6f9139e10613d5bf45e5682c53b1a3755c31597d635472e16806f1` |
| .metis-web/9a79b1f9f9db4dcabf7df808463f6829.bin | 1,693 | `160eb13b14f090301fade2fd31c12a6e34523ff9bc369418e6e0b7047e2d22fe` |
| .metis-web/874195e93b7845138e4d39cd485a60c5.bin | 14 | `e42ed78c5a146c8f76c63e410eed3e3976cc20036a6decfa41707fa3e9aac6c5` |
| .metis-web/d9027eb31dfe419893edfae3bf8a997b.bin | 24 | `c607f34a660b169a040fe406fba272d747b0f2258aeb47ab9973cabc78a526cd` |

<sub>METIS writeup — 更新: 2026-11-23 22:37 JST</sub>
