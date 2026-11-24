# voyage

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | voyage |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:05 JST） |
| Flag | `⟦answer:alpacahack-daily/voyage.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, archive, cpio, initramfs, xor, kernel-ctf |
| 問題URL | https://alpacahack.com/daily/challenges/voyage |
| METIS run | `c2603326e0c14948a77dd900c16e8233` |

## 概要

voyage は Linux カーネル CTF 形式の配布物で、tar.gz 内の initramfs.cpio に /flag.txt が暗号化されて同梱されていた。print_flag.py の単一バイト XOR（鍵 42）を解くだけでフラグが得られ、リモートへのアクセスは不要だった。

## 解析

配布物は bzImage・initramfs.cpio・run.sh（QEMU 起動）からなる。initramfs は newc 形式の cpio で、/flag.txt はファイル内容が 42 との XOR で暗号化されている。鍵は print_flag.py に書かれており、ファイルパスを指定して実行する想定だった。カーネルを起動せず、cpio を直接読めば十分である。

## 解法

1. tar.gz を展開し、voyage/initramfs.cpio を取り出す。
2. cpio（newc, magic 070701）を走査し、flag.txt の本体バイト列を読む。
3. 各バイトを 42 と XOR して UTF-8 として復号し、末尾の 'flag is here:' 行を取り出す。

```python
text = bytes(b ^ 42 for b in body).decode('utf-8')
```

ソルバーは offline で動作し、配布 archive のパスを引数に取る。

## 使用したスクリプト

- [voyage-solver.py](files/voyage/voyage-solver.py)

## 学び・再利用できる手法

- カーネル CTF でも、initramfs の同梱ファイルを静的に読むだけで済む場合がある
- 同梱の復号スクリプトの鍵とパスは、そのまま再利用できるか先に確認する

- **initramfs (newc cpio) の静的走査による同梱ファイル抽出**（misc）: カーネル CTF の initramfs.cpio は newc 形式の単純な連続構造なので、110 バイトのヘッダを読み、名前とファイルサイズで 4 バイト境界を揃えながら本体を切り出せば、カーネルを起動せずに中身を取り出せる。
  - 適用条件: 配布物に newc 形式の initramfs が含まれ、必要なファイルが平文または単純な XOR で保護されている場合。
- **同梱復号スクリプトの鍵を使った単一バイト XOR の逆算**（misc）: 配布された復号用スクリプトに鍵が書かれている場合、その鍵で暗号化済みファイルを直接 XOR すれば平文が得られる。ホスト上で challenge のプログラムを実行する必要はない。
  - 適用条件: 暗号化ファイルの鍵と方式が配布物内のスクリプトに明示されている場合。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:05 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,198 | `6b0b9d69eaa2f9a0550e8ad47a46064d4ed9e184b0849137cb59e3cc4a3b0fe9` |
| 01-00-voyage.tar.gz | 14,992,006 | `b53eea979a77b87537fa03c8d19b4f8ba3fdcbdd556ecb5717150cb222e0d2b6` |

<sub>METIS writeup — 更新: 2026-11-24 12:05 JST</sub>
