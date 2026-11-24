# Flag Printer 20XX

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | flag-printer-20xx |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:42 JST） |
| Flag | `⟦answer:alpacahack-daily/flag-printer-20xx.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, python, proc-self-mem, cpython-internals, small-int, arbitrary-write |
| 問題URL | https://alpacahack.com/daily/challenges/flag-printer-20xx |
| METIS run | `8646381d4ff945298a06df72199c6ca8` |

## 概要

id(0) の漏えいと /proc/self/mem への 1 バイト書き込みで、CPython の小整数オブジェクトの値を書き換える問題。ループ境界や添字に使われる小整数を書き換えると、フラグの接頭辞以外の文字を出力させられる。1 接続で 1 バイトしか書けないため、2 回に分けて読み出す必要がある。

## 解析

漏えいした id(0) から、小整数 k のオブジェクトは id(0) + 32*k にある（ob_digit は +24）。出力ループ range(len("Alpaca{")) の上限 7 のオブジェクトを 11 に書き換えると、スロット 7 が flag[11] を出力し、flag[8..10] は通常どおり出る。一方、スロット 6 のオブジェクトを 7 に書き換えると flag[7] を読める。上限オブジェクトと添字 7 のオブジェクトが同一のため、1 接続で全文字は取れない。

## 解法

1) 接続直後の 'Hint: id(0) = N' から N を取得する。2) モード hi: 書き込み先 N + 7*32 + 24 に 0x0b を書く。出力 11 文字のうち 8〜10 番目が flag[8..10]、7 番目が flag[11]（期待値 '}'）。3) モード lo: 書き込み先 N + 6*32 + 24 に 0x07 を書く。出力 'Alpaca' の後の 1 文字が flag[7]。4) 2 つを結合する。核心: /proc/self/mem の 1 バイト書き込み（seek 先は N + 32*k + 24）で、小整数キャッシュの digit を書き換える。

## 使用したスクリプト

- [flag-printer-20xx-solver.py](files/flag-printer/flag-printer-20xx-solver.py)

## 学び・再利用できる手法

- 小整数キャッシュは静的配列なので、既知アドレスから他の値のオブジェクトを書き換えられる
- 境界と添字が同じオブジェクトだと衝突するので、書き換える対象を別の添字にずらすと 1 文字ずつ読み出せる

- **CPython 小整数キャッシュの digit を /proc/self/mem で書き換える**（misc）: id(0) から既知オフセットにある小整数オブジェクトの ob_digit を 1 バイト書き換え、ループ境界や添字の値を変える。
  - 適用条件: id(0) などのアドレスが漏えいし、/proc/self/mem への 1 バイト書き込みが可能な Python プロセス。小整数は 64bit CPython でおおむね 32 バイト間隔。
- **上限と添字が同じ整数の衝突を避けて分割読み出しする**（misc）: range の上限に使う整数を書き換えると、同じ値の添字位置も変わる。添字 k のオブジェクトを別の値に書き換えるか、上限側を書き換えるかを 1 回ずつ選び、2 接続で結合する。
  - 適用条件: 1 回の書き込みしか許されず、書き込み対象のオブジェクトが上限と添字の両方に使われる場合。負の添字は str の添字として有効な場合に限る。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:42 JST
- 使用アクション数: 13（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:42 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,449 | `68a2e268b7e1a48077bc94a696ec0b0d9195687ccdc0146fac03ce898470b3f4` |
| 01-00-flag-printer-20xx.tar.gz | 785 | `c9cc2a1177527e30ddccdf7f790cc7aaddab1ff081da77bed09b76ffa954e1b1` |
| .metis-derived/bbbe922aec9c442eb75b0dc740f7d083.bin | 10,240 | `bacf262675fdce269ad764223904ec594bbe357d0af9e5f997907b0cc79cbb85` |
| .metis-derived/80e4b19f23714291ba20d691cf6df896.bin | 318 | `6d48090c4af55ba98d713994b07ff141351063364b4d77faa2f16fbdb50d2c04` |
| .metis-remote/4d9b111afbf4435f8919bcbfe3bbcf6b.recv | 63 | `d49bcab347c76913d87e2214c48381b9b077d7b19b7cbd6fba7492eaf5af62cf` |
| .metis-remote/26a453178da54befa59c5f6b14aa3c65.recv | 59 | `65e46c2d29ec2bdaa5f960420ad61eec20ac002430fe655d5c169dc41d12ff22` |

### 接続先

- 34.170.146.252:37103

<sub>METIS writeup — 更新: 2026-11-24 12:42 JST</sub>
