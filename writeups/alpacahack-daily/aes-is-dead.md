# AES is dead

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | aes-is-dead |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/aes-is-dead.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, AES, ECB, BMP, image |
| 問題URL | https://alpacahack.com/daily/challenges/aes-is-dead |
| METIS run | `c137e26a6bc84c4cb09844c029a5637a` |

## 概要

AES-ECB で暗号化された BMP 画像 (flag.enc) を、同一平文ブロック=同一暗号文ブロックという性質を使って可視化し、フラグ文字列を目視で読み取る ECB penguin 問題。

## 解析

ECB は同じ 16 byte 平文ブロックを同じ暗号文に写すため、白背景のブロックが最頻出暗号文として現れ、画像の構造が漏れる。BMP ヘッダ 54 byte + 行 stride (4 byte 切り上げ) と総サイズ (pad 後 883440) から幅・高さ候補を列挙できる。

## 解法

1) サイズから (w,h) 候補列挙。2) 最頻ブロックを白とし、各ブロックを 16 byte 分 白/黒 に展開。3) 行ずらし S について f[i]==f[i+S] の一致率を最大化する stride を探索(445 block ≒ 7124 byte → 2374x124)。4) その幅で PNG を描画して文字を読む。

## 学び・再利用できる手法

- ECB は暗号文の同一ブロック頻度だけで画像構造が漏れる
- 幅不明は自己相関(行ずらし一致率)で推定する

- **ECB 暗号化 BMP の可視化と幅推定**（crypto）: 最頻暗号文ブロックを背景とみなして白黒マップ化し、ブロック列の自己相関が最大となる stride から画像幅を復元して文字を読む。
  - 適用条件: ECB で暗号化された単純な背景を持つ非圧縮画像で、ヘッダサイズが既知

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 381,792 | `563ff105e30b3656555958a0ba07de2f95a5e40ac838ed3b820c1fe689672362` |
| 01-00-aes-is-dead.tar.gz | 116,127 | `6c36fa4cb7aec4eeacaba6747cf50ab4a3de18638d102f1a11c1a7ef6bdcc686` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
