# zen.zip

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | zen-zip |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 01:03 JST） |
| Flag | `⟦answer:alpacahack-daily/zen-zip-zen.zip.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | zip, zipcrypto, known-plaintext, misc |
| 問題URL | https://alpacahack.com/daily/challenges/zen-zip |
| METIS run | `3aea2bf59cea47769b184044c84359f0` |

## 概要

zen.zip は zip -0 -P で作られ、zen.txt（`python -m this` の出力）と flag.txt が同じパスワードの ZipCrypto で暗号化されている。zen.txt の平文は手元で再現できるので、ZipCrypto の既知平文攻撃で内部鍵を復元し、flag.txt を復号した。

## 解析

make_zip.sh を読むと zen.txt は `python -m this` の出力で、857 バイトの既知平文が得られる（CRC32 一致を確認）。zip -0 なので圧縮されず、暗号文と平文が1対1で対応する。ZipCrypto は 96 ビットの内部状態だけでパスワードに依存しないため、12 バイト以上の連続した既知平文があれば Biham–Kocher 攻撃で状態を復元できる。同じパスワードの別エントリは、同じ初期状態から復号できる。

## 解法

1. `python3 -I -c 'import this'` で zen.txt の平文を作り、CRC32 が中央ディレクトリの値と一致することを確かめる。
2. METIS の `metis.core.ctf_zipcrypto.known_plaintext_attack(ciphertext, plaintext, 12, extra=check_bytes(entry))` を呼ぶ（12 は暗号化ヘッダの後ろ）。Z reduction の後、5秒で鍵 x/y/z が見つかった。
3. その鍵で `decrypt_member(data, 'flag.txt', keys)` を実行し、CRC32 714e3d51 の一致を確認した。

METIS の zipcrypto_attack ツールは sandbox の worker が残っていたため失敗した。モジュールを直接呼ぶときも、標準入力からのスクリプトでは multiprocessing の worker が起動しないので、ファイルにしたスクリプトから実行した。

## 使用したスクリプト

- [zen-zip-solver.py](files/zen-zip/zen-zip-solver.py)

## 学び・再利用できる手法

- 生成スクリプトが公開されていれば、暗号化 ZIP の中の既知ファイルが既知平文になる
- ZipCrypto はパスワードの強さに関係なく、12 バイト以上の既知平文で破れる
- multiprocessing を使う処理はスクリプトをファイルにして実行する

- **生成手順から復元した既知平文による ZipCrypto 既知平文攻撃**（misc）: 暗号化 ZIP の生成スクリプトから、中のファイルの1つ（定型の出力など）の平文が分かる場合、無圧縮ならその平文と暗号文から Biham–Kocher 攻撃で ZipCrypto の内部鍵を復元できる。同じパスワードの他のエントリは、復元した初期状態でそのまま復号できる。CRC32 の一致で平文と結果を確かめる。
  - 適用条件: ZipCrypto（AES ではない）で、12 バイト以上の連続した既知平文がある。圧縮されている場合は圧縮後のバイト列が既知である必要がある

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 01:03 JST
- 使用アクション数: 21（official_flag_submission_browser ×1, read_only_artifact_analysis ×20）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 01:03 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,668 | `e0a087584627d44262c68a7f75ca1000cd9b3c5c4faaa78ca72f8ceae781d941` |
| 01-00-zen-zip.tar.gz | 1,842 | `95afc2bc3b74384628517b87dd373f4bdd6e53f59c867087096ba67464c38dae` |
| .metis-derived/048576b39c164d23b4d8aca716999acf.bin | 10,240 | `7cd2b62b918fd3d64fecb64bf3abef640131632184bcf01088285f95a2a97957` |
| .metis-derived/608ae0a073414d2693e076b43d1338f4.zip | 1,151 | `ddf1f2df6596248a6bcfce02abeec02040a6852a23baed08fb177eb74fc1803f` |
| .metis-derived/3e6f2cb1363e49a39ec05f0784ffdabe.bin | 10,240 | `7cd2b62b918fd3d64fecb64bf3abef640131632184bcf01088285f95a2a97957` |

<sub>METIS writeup — 更新: 2026-11-24 01:03 JST</sub>
