# Erased Secret

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | erased-secret |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:23 JST） |
| Flag | `⟦answer:alpacahack-daily/erased-secret.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, stack-leak, uninitialized-memory, out-of-bounds-read, hash-preimage-via-leak |
| 問題URL | https://alpacahack.com/daily/challenges/erased-secret |
| METIS run | `13ee25af90c14dde9f1130d19e05a617` |

## 概要

C製のサーバで、ランダムな32桁hex秘密のSHA256だけが提示され、秘密を入力すると正解判定でflagが出るMisc問題。秘密のバッファは消去されているが、未初期化のスタック配列 mem[] を添字チェックなしで読める ? コマンドから、消し忘れのスタック残留データを回収して秘密を復元する。

## 解析

脆弱性は2点。(1) challenge() の u8 mem[0x100] が未初期化で、? コマンドが mem[i] を境界チェックなしで出力する。i は size_t なので、負のオフセットは2^64ラップで指定でき、スタック上の前段関数(prepare や SHA256)の残留値に届く。(2) 秘密は prepare() で memset により消去されるが、その時点でスタック上に残るコピー（SHA256 の内部コンテキストや前段フレーム）が上記の読み出しで見える。消去は『見えなくする』ことにはならない点が本質。

## 解法

1. 接続直後の hash: 行から目標ハッシュを得る。
2. ? コマンドで mem[i] を連続オフセット（0..1023 と 2^64-1 から逆方向）に対して読み、バイト列を復元する。
3. 連続する hex 文字列（[0-9a-f]）の長さ32の窓を全て試し、SHA256 が目標と一致するものを秘密とする。
4. ! を送り、secret: に秘密と改行を送る。判定が通ると win() が flag.txt を出力する。

核となる処理（概念）:
  payload = b''.join(b'?\n%d\n' % (i % 2**64) for i in idxs)
  if sha256(window32) == target: secret = window32

## 使用したスクリプト

- [erased-secret-solver.py](files/erased-secre/erased-secret-solver.py)

## 学び・再利用できる手法

- 消去(memset)しても、同じ関数内のコピー（SHA256 の内部状態など）や前段フレームはスタックに残る。
- 未初期化ローカル配列への添字付き読み出しは、負のオフセットや境界外も含めてスタック全体の情報漏えいになる。

- **未初期化スタック配列の境界外読み出しによる残留秘密の回収**（pwn）: 添字の境界チェックがない読み出し機能で、未初期化配列の周辺にあるスタック残留値を走査し、既知のハッシュに一致する窓を探す。
  - 適用条件: 未初期化ローカル配列を添字で読めること。秘密がスタック上の残留コピーとして残ること。目標ハッシュが既知であること。
- **size_t の2^64ラップによる負方向オフセット指定**（pwn）: 符号なし添字に 2^64-k を渡して、配列の手前（低アドレス）側の残留データを読む。
  - 適用条件: 添字が符号なし型で、境界チェックが無いこと。

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:23 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:23 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,668 | `4227b321bca28e8053bcd4c624643825d357ed46a8ca44adbec9c9024a5f87dd` |
| 01-00-erased-secret.tar.gz | 5,521 | `37bfb34303edc58bcac97ad74d27a2674b48b708af9952151c7a59371748a949` |
| .metis-derived/29d153125c804a6282f5d34b4c164997.bin | 30,720 | `53d54a6ace9bce4c82613640c5d818c874dcc4358fd146b53390bfa294d7a741` |
| .metis-derived/34d44ced9f9f40588987ddd739c4e3e0.bin | 16,912 | `857aeb94fe332304faf60d1c9b45a98e69829f37c721d9d0c22b480c4a0e42e0` |
| .metis-remote/84391d2d3b5942f4a4ad891bc3f7c66f.recv | 8,033 | `4a44bf00a523b5c75ee03d5253ca25d57b0ee25e52dd5d32f513fe011d160b03` |

### 接続先

- 34.170.146.252:50763

<sub>METIS writeup — 更新: 2026-11-23 20:23 JST</sub>
