# Mirage

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | mirage |
| カテゴリ | rev |
| 配点 | 2.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/mirage.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, lfsr, xor, keystream |
| 問題URL | https://alpacahack.com/daily/challenges/mirage |
| METIS run | `1a141fbab18b4dc5a86e55389485ad1f` |

## 概要

入力 19 文字を 16bit LFSR (seed 0xACE1, taps 0/2/3/5, 右シフト) のキーストリームの下位 7bit と XOR して埋め込み配列 enc と比較する rev 問題。キーストリームを Python で再現して enc と XOR し flag を得て、sandbox で配布バイナリに入力して "correct!" を確認した。

## 解析

chal.c の step() は `bit = (s ^ s>>2 ^ s>>3 ^ s>>5) & 1; s = (s>>1) | (bit<<15)`。各文字で先に step してから `buf[i] ^ (state & 0x7F) == enc[i]` を検査する。キーストリームは入力に依存しないので、enc と XOR するだけで復号できる。

## 解法

キーストリームを再現して enc と XOR する。
```python
s=0xACE1; out=''
for e in enc:
    b=(s^(s>>2)^(s>>3)^(s>>5))&1; s=(s>>1)|(b<<15)
    out+=chr(e^(s&0x7F))
```
得た文字列を sandbox で配布バイナリに入力し "correct!" を確認した。

## 学び・再利用できる手法

- 入力非依存のキーストリームとの XOR 比較は、比較ロジックをそのまま移植して逆算するだけで解ける。
- step を比較の前に行うか後に行うかの順序を取り違えないよう、ソースの順に移植する。

- **入力非依存の LFSR キーストリームを再現して XOR 比較を逆算する**（rev）: フラグ検査が「入力 ^ PRNG/LFSR 出力 == 定数配列」で、PRNG の状態が入力に依存しない場合、PRNG を同じ seed・taps・更新順で再実装し定数配列と XOR すれば正解入力が得られる。マスク (下位 7bit など) と step のタイミングをソース通りに合わせる。
  - 適用条件: 検査ロジックのソースまたは disassembly が読める。キーストリームが固定 seed で入力に依存しない。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,389 | `909e89d2375ed21cabb3e6310b014867fac9dca9c04e7cf1bf075d6e23723caf` |
| 01-00-mirage.tar.gz | 3,129 | `fb9cb2e7e747293d7152db5ad808e5cf09f0d24d3c877ebe9883817743933101` |
| .metis-derived/98ce027d52d84333928911b6a853fa9d.bin | 20,480 | `6f830078a0d69d6b8c9032abf2d1249ad3b7b02b6acbbc711a034e28c5a3b512` |
| .metis-derived/dbb0fcd9fb674120a907e9edaa5b189d.bin | 16,104 | `5490deee0586bdc35f533e59fe8010b261b9a776b0af206b1cdb8beadb90f03e` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
