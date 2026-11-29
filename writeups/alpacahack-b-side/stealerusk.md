# Stealerusk

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | stealerusk |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/stealerusk.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | malware, pcap, aes-cbc, ghidra |
| 問題URL | https://alpacahack.com/daily-bside/challenges/stealerusk |
| METIS run | `2f22cd39a3144ea4ad77cb87b3ac756f` |

## 概要

Windows のインフォスティーラーを模したバイナリと通信の pcap。POST の本体は AES-128-CBC で暗号化された Web カメラ画像で、鍵はバイナリに埋め込まれている。

## 解析

pcap には POST /waiwai が 1 件ある。chal.exe を Ghidra で読むと BCrypt の AES（CBC）で暗号化し、ランダムな 16 バイトの IV を先頭に付けて送っている。鍵は .rdata の固定値。

## 解法

TCP を再組み立てして本体（97760 バイト）を取り出した。鍵を read_bytes で読み、先頭 16 バイトを IV として復号すると 1280x720 の JPEG になり、手書きのフラグが写っていた。バイナリは実行していない。

## 使用したスクリプト

- [re.py](files/stealerusk/re.py)

## 学び・再利用できる手法

- **マルウェアの送信データを埋め込み鍵で復号する**（rev）: BCrypt などの暗号 API の呼び出しを追うと鍵とモード、IV の置き場所が分かる。通信の pcap があれば静的解析だけで送信内容を復元できる。
  - 適用条件: 暗号化して外部へ送るバイナリと、その通信の pcap が両方配られている

## 参考

- https://alpacahack.com/daily-bside/challenges/stealerusk

## METISの記録

- 期間: 2026-11-29 08:31 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 365,608 | `8f8ccfb1fbe11d34f03bb64c6b075f6185fe113002aa865920930a62412dccf4` |
| 01-00-stealerusk.tar.gz | 108,657 | `6fc36df76c3e8e98c39e5869ce9aa75ec50ad2aa32d557f686b100bee7c86e2f` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
