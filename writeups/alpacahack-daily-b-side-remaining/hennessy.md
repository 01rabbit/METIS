# Hennessy

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | hennessy |
| カテゴリ | Crypto |
| 配点 | 1 |
| 状態 | 引き継ぎ待ち |
| Flag | - |
| タグ | aes, collision, key-schedule, chosen-ciphertext |
| 問題URL | https://alpacahack.com/daily-bside/challenges/hennessy |
| METIS run | `784fac6b96424c0ea1c9c21d9ae2a220` |

## 概要

ランダム逆S-boxの衝突等値類からAES-128最終ラウンド鍵を復元する解法。インスタンス起動にサインイン済みブラウザが必要なためhandoff。

## 解析

標準AESで表示されるTESTERは D_key(main_ct)。復号オラクルの公開 inv_Sbox はランダム写像であり衝突を持つ。暗号文の1バイト x だけを変えると、第1 InvSubBytes の入力は x XOR round_key_10[i]（InvShiftRowsで位置だけ移る）。写像出力が衝突した2入力は以後も同一状態なので、最終平文も一致する。256応答の等値類を公開写像 inv_Sbox[x XOR k] の等値類と k=0..255 で比較すれば、対象の最終ラウンド鍵バイトが一意に決まる。16バイトを回収後、AES-128 key scheduleを逆算してmaster keyを得て、AES(key).encrypt_block(TESTER)からmain_ctを計算できる。

## 解法

サインイン済み問題ページで Spawn Challenge Server を押し、表示されたHOSTとPORTに対して `python3 .metis-state/work/hennessy-src/solve.py HOST PORT` を実行する。ソルバーは4096回のdecrypt問い合わせ、鍵復元、main_ct計算、check送信まで自動実行し、最後にflagを表示する。得たflagを `.metis-state/work/hennessy.candidate` に改行なしで保存し、問題ページのフォームで提出後、run 784fac6b96424c0ea1c9c21d9ae2a220 にattestする。

## 使用したスクリプト

- [solve.py](files/hennessy/solve.py)

## 学び・再利用できる手法

非全単射S-boxを使う復号オラクルでは、値そのものを逆算せず、出力衝突が後段の可逆変換で保存されることを利用して鍵加算前のXORシフトを同定できる。


## METISの記録

- 期間: 2026-11-29 07:57 JST 〜 2026-11-29 08:02 JST
- 使用アクション数: 4（read_only_artifact_analysis ×4）

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,753 | `d8f2ed61594ea179b5405148bc0fbeddd00e8b37df18cd36e10f6067f39c8c4a` |
| 01-00-hennessy.tar.gz | 4,056 | `83c5db963c48271c74fb4e96d9f1ad531a9060506ff4857db476ccb89a92ad71` |

<sub>METIS writeup — 更新: 2026-11-29 08:04 JST</sub>
