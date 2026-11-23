# func-array

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | func-array |
| カテゴリ | pwn |
| 配点 | 2.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:40 JST） |
| Flag | `⟦answer:alpacahack-daily/func-array.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, oob-index, function-pointer, saved-rip, non-pie, ret2win |
| 問題URL | https://alpacahack.com/daily/challenges/func-array |
| METIS run | `ec1d71b9c53b45f9a2f1930560f9103d` |

## 概要

unsigned int の index で 3 要素の関数ポインタ配列 (スタック上, rbp-0x20) を境界チェックなしに引いて呼び出すバイナリ。index=5 で saved return address (main 内で `call vuln` の次にある `call win` 命令を指す) を関数ポインタとして呼び出させ、win() から /bin/sh を得た。

## 解析

vuln() は `scanf("%u", &choice)` の値をそのまま `alpaca_functions[choice]()` に使う。配列は rbp-0x20 から 3 要素 (rbp-0x20, -0x18, -0x10)、rbp-8 が canary、rbp+0 が saved RBP、rbp+8 が saved RIP。disassembly `mov rdx, [rbp+rax*8-0x20]; call rdx` より index 5 は rbp+0x8 = saved RIP。main は `call vuln` の直後に `call win` があるので、戻り先アドレスはそのまま win を呼ぶ命令を指す。non-PIE でリーク不要。win 内の `mov $0,%spl` がスタックアラインメントを整えるので system() も落ちない。

## 解法

index に 5 を送り、続けてシェルコマンドを送るだけ。
```python
sys.stdout.write("5\n"); sys.stdout.flush()
time.sleep(0.5)
sys.stdout.write("cat /flag.txt; cat flag.txt; exit\n")
```
sandbox (qemu) で "You Win!" と id 実行を確認し、`metis remote pipe` で本番から flag を取得した。

## 使用したスクリプト

- [func-array-solver.py](files/func-array/func-array-solver.py)

## 学び・再利用できる手法

- 関数ポインタ配列の OOB read は、スタック上の saved RIP を「呼び出し先」として再利用できる。
- 呼び出し元の戻り先直後に目的の関数呼び出しがあるかを main の disassembly で確認すると、アドレス計算すら不要になる。

- **境界チェックのない関数ポインタ配列 index で saved RIP を呼び出させる**（pwn）: スタック上の関数ポインタ配列を未検証 index で読み出して call する実装では、配列先頭から saved RIP までの距離 (8 バイト単位) を index に指定すると、呼び出し元の戻り先アドレスを関数として呼べる。戻り先の直後に win 相当の呼び出しがある構造なら、それだけで目的コードに到達する。
  - 適用条件: 関数ポインタ配列がスタック上にあり index の上限チェックがない。rbp 相対オフセットが disassembly で読める。戻り先や近傍のスタック値に有用なコードアドレスがある (non-PIE なら確実)。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:40 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×11, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:40 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,032 | `5ceb1ee0c25df777497503c3df6b0999c2141f272f8728714855f7accd17e1f9` |
| 01-00-func-array.tar.gz | 3,970 | `ef324f4d73aecb4104c5794c6f19b2fd569f4c7f296cb0630280275595c51934` |
| .metis-derived/db7e932730f14c6786f8db161aa59475.bin | 30,720 | `09e2c8f327f13edb33f06a3f17f3ff91c2d4b072f66e560857841efe9b56e815` |
| .metis-derived/83c28a74ae084c87961b8880194c4cfd.bin | 16,392 | `ddd44d71a01ed96b058e45bc9400f001c806847f32112e2e95e5b8b0f7e0ee21` |
| .metis-remote/75c9ea0db335487aa28422244f4e5898.recv | 167 | `54185451ce5a44a7e7a92a8057ef2f231bb60ec63b863034a7d54e7372dfdd06` |

### 接続先

- 34.170.146.252:47254

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
