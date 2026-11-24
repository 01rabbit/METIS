# Xored PNG

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | xored-png |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:05 JST） |
| Flag | `⟦answer:alpacahack-daily/xored-png.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, forensics, png, xor, known-plaintext, file-format |
| 問題URL | https://alpacahack.com/daily/challenges/xored-png |
| METIS run | `c89da8dcf7c64f2490ded96e665ad855` |

## 概要

PNG 画像全体を 16 バイトの固定鍵で XOR した暗号化ファイルが配布される。PNG の固定ヘッダ（シグネチャと IHDR）を既知平文として鍵を復元し、全体を復号して画像内に描かれたフラグを読み取る問題。

## 解析

chal.py は flag.png の各バイトを key[i % 16] で XOR して flag.png.xored を出力する。鍵は環境変数 KEY_HEX で与えられ、既定値では復号できなかった。PNG は先頭 16 バイト（シグネチャ 8 バイト + IHDR の長さとタイプ）が固定なので、暗号文との XOR から鍵 16 バイトが一意に復元できる。復号後は全チャンクの CRC が一致し、正しい PNG として描画された。

## 解法

1. 配布 tar から flag.png.xored を取り出す。
2. 既知平文 89504e470d0a1a0a0000000d49484452 と暗号文先頭 16 バイトを XOR して鍵を得る。
3. 鍵を先頭から循環させて全体を XOR し直し、flag.png として保存する。
4. チャンク CRC を検証して画像を開き、描かれた文字列を読む。
key = bytes(c[i] ^ known[i] for i in range(16))
out = bytes(c[i] ^ key[i % 16] for i in range(len(c)))

## 使用したスクリプト

- [xored-png-solver.py](files/xored-png/xored-png-solver.py)

## 学び・再利用できる手法

- 固定ヘッダを持つファイル形式の XOR 暗号は既知平文攻撃で鍵が即座に復元できる
- 既定の鍵値を当てにせず、暗号文と既知平文から鍵を逆算する

- **既知ファイルヘッダによる XOR 鍵の逆算**（misc）: PNG のシグネチャと IHDR など固定の先頭バイトを既知平文として暗号文と XOR し、循環鍵を復元する。
  - 適用条件: 鍵長が既知または推定可能で、暗号化対象が固定ヘッダを持つファイル形式であること。
- **復号後の PNG チャンク CRC 検証**（forensics）: 復号候補を PNG として解析し、各チャンクの CRC32 が一致するかで鍵と復号結果の正しさを確認する。
  - 適用条件: 画像形式で CRC を持つチャンク構造を持つこと。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:05 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,513 | `66bc0fe207c27e66f79056642c5329739f88b8ef549cb88861619dc5c0cd8a55` |
| 01-00-xored-png.tar.gz | 22,092 | `58c1cb54f9de271b31e01c7355a8e6e0fb3876f293bf51bbb1bd3b67bafa299d` |
| .metis-derived/a15952d4805d4d17808be4f1a3bbc121.bin | 30,720 | `8f6a16e467b9af0aa0d1160f4bb62dabdbd604c9915283016f4f393ef08fe3f0` |
| .metis-derived/ac95802c31464c57bf25e2b12465d231.bin | 22,234 | `655c15296d925490a8df19cecb50d7db44325e698a0bd2e320e09bc7e4c61949` |

<sub>METIS writeup — 更新: 2026-11-24 12:05 JST</sub>
