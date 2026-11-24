# what-is-my-pointer

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | what-is-my-pointer |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 01:03 JST） |
| Flag | `⟦answer:alpacahack-daily/what-is-my-pointer.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | heap, uaf, safe-linking, arbitrary-read |
| 問題URL | https://alpacahack.com/daily/challenges/what-is-my-pointer |
| METIS run | `1883e65367b74204a277c7f83a0aa6a2` |

## 概要

free 後も item ポインタが残る UAF と、任意アドレスを %s で表示できる option 4 を組み合わせる。freed tcache chunk の safe-linking 値から heap ページを leak し、同ページ内の flag chunk を直接 print する。

## 解析

item が free 後も NULL 化されないため read(puts) で freed chunk の先頭 8 byte (tcache next = (addr>>12) ^ 0) が漏れ heap ページ番号が得られる。option 4 は任意ポインタを printf("%s") するので、flag は malloc(f_sz) で fopen/FILE buffer の直後に置かれ item の直前 (item-0x20) に隣接し、同じ heap ページ内にある。

## 解法

1. 1:allocate、2:free、3:read で、解放済みチャンクの tcache next を読む。safe-linking なのでこれは item のアドレス >> 12 で、item のページになる。
2. ヒープの並びは、先頭ページに FILE 構造体（fopen）、flag のチャンク（malloc(f_sz)、先頭 +0x480 付近）、stdio のバッファ（0x1000）の順で、item は1ページ後ろにある。
3. 4:print pointer の printf("%s", ptr) で、page-0x1000 から page+0x1000 まで 0x10 刻みで読み、Alpaca{ を含む行で止める。最初の実装は item のページだけを探して見つからず、範囲を前のページまで広げて取れた。

## 使用したスクリプト

- [what-is-my-pointer-solver.py](files/what-is-my-p/what-is-my-pointer-solver.py)

## 学び・再利用できる手法

- UAF read は safe-linking でも heap ページ上位 bit を leak できる
- 任意 %s read は mapped な heap 範囲だけ走査すれば crash せずに flag を探せる

- **safe-linking leak から heap ページを得て heap 内の秘密を走査読み出し**（pwn）: 解放済み tcache chunk の next 値 (addr>>12) から heap ページを求め、任意 %s read で同ページを走査して秘密文字列を探す。
  - 適用条件: free 後に dangling pointer を表示でき、任意アドレス文字列表示がある。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 01:03 JST
- 使用アクション数: 25（official_flag_submission_browser ×1, read_only_artifact_analysis ×13, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×9）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 01:03 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,929 | `3043497e22cbf52c760ba5538552675588f68f75e232f0f0d53b199d5ce6d83d` |
| 01-00-what-is-my-pointer.tar.gz | 4,610 | `f994df6bea04e05f783860da3fcd3106a62bf8cad86cc85bfe23779841a25e2c` |
| .metis-derived/b0a985f734234c7da1f87bba8e000b02.bin | 30,720 | `4505e89f33bbfb4a013faed7f055115f1e572e6cabb3292c5bae791eef0deffc` |
| .metis-derived/a654e046766d4c3683855cbd0bb2760f.bin | 16,656 | `763e66c06cb90a0cc8f13817354aad7be224b4e82fcc518c6a7ab2898cd85ae6` |
| .metis-derived/50bebb1ffaca4ee680b4b03b2abb4a74.bin | 17 | `34ca1dd93a96033734e3e6fa410b5fc3cf0a361dd835dfb1a2ac23b6b0337972` |
| .metis-derived/18f841792a654611bdf931f905bbab88.bin | 30,720 | `4505e89f33bbfb4a013faed7f055115f1e572e6cabb3292c5bae791eef0deffc` |
| .metis-remote/2543d308888744da8604a39452f8a423.recv | 1,463 | `4bbb573ab88aa24ee410815bd320cb3776c69eeee60edefaa8f1e1bfef176a37` |

### 接続先

- 34.170.146.252:51744

<sub>METIS writeup — 更新: 2026-11-24 01:03 JST</sub>
