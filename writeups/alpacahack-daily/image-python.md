# Image Python

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | image-python |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:31 JST） |
| Flag | `⟦answer:alpacahack-daily/image-python.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | jail, polyglot, gif, libmagic, exec, python |
| 問題URL | https://alpacahack.com/daily/challenges/image-python |
| METIS run | `759664ddb2254d67b6d1095acb3f3d46` |

## 概要

入力のバイト列を libmagic の file --mime-type で判定し image/* なら exec() で実行する jail。画像ヘッダとして成立しつつ有効な Python ソースにもなるポリグロットを作り、画像判定を通過させてフラグを読み出す。

## 解析

判定は file の MIME 判定のみで、判定通過後のバイト列をそのまま exec() している。画像形式の先頭マジックは ASCII の識別子として解釈できるため、GIF89a を先頭に置けば GIF89a=... という代入文になる。ヘッダの残りのバイトは末尾のコメント内に収め、NUL・改行・0x80 以上のバイトを含めないことで Python の構文エラーを避ける。BMP は DIB ヘッダサイズの上位バイトに NUL が必要なため不可だった。

## 解法

1. 先頭を GIF89a にし、続けて =__import__('os').system('cat flag.txt')# を置く。末尾は ASCII の任意バイトでよい。
2. file --mime-type が image/gif を返すことを確認し、compile() で構文だけ確認する。
3. hex 入力として送信すると、jail は exec() で payload を実行しフラグを出力する。

```python
PAYLOAD = b"=__import__('os').system('cat flag.txt')#"
GIF = b"GIF89a" + PAYLOAD + b"  AA  "
assert b"\x00" not in GIF and b"\n" not in GIF and max(GIF) < 0x80
```

## 使用したスクリプト

- [image-python-solver.py](files/image-python/image-python-solver.py)

## 学び・再利用できる手法

- 型判定だけで安全を担保する入力検証は、判定を通ったデータをそのまま実行すると破られる。
- 画像マジックは ASCII 識別子として解釈できる場合があり、ポリグロットの起点になる。

- **画像マジックを Python 識別子にするポリグロット**（misc）: GIF89a など ASCII の先頭マジックを代入文の左辺にし、残りのヘッダを末尾コメントに隠して file の MIME 判定と Python 構文の両方を満たす。
  - 適用条件: file --mime-type で image/* を判定し、その後 exec() や eval() に渡す jail。NUL と非 ASCII バイトが使えない。
- **BMP ヘッダの制約確認**（misc）: BMP は DIB ヘッダサイズの上位バイトに NUL が必要で、NUL 禁止の Python ソースには使えないと確認した。
  - 適用条件: 同種の jail で画像形式を選ぶ際に、必須フィールドの NUL 有無を先に確認する。

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:31 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:31 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,406 | `25c18e88d947a8b215364b05713699aa2aa786ab12ec7a880bc8b0680016949c` |
| 01-00-image-python.tar.gz | 828 | `34acf721107d78078035f49924b873c43a0e916c203b76af12c651fffbaf28c6` |
| .metis-derived/3bb316f7307442d3b6f5ab6a90000286.bin | 10,240 | `5a2f10b96aa079a4e5cc94511e4f941d89597c6d32c36bed0eb8eb8ed5e339a8` |
| .metis-derived/80412a673be9473aadf06d1db8fb6f73.bin | 271 | `ad9e51e614e74ac34e2b1e90ae7de93a14f6533158081d42662ba48bdb4eea15` |
| .metis-remote/24a74f69972549549a5155043dc7c8c8.recv | 45 | `58035335a351a43e13cb62fb0a66e336250037230c500b0ce6df500cf715d5dc` |

### 接続先

- 34.170.146.252:30269

<sub>METIS writeup — 更新: 2026-11-23 20:31 JST</sub>
