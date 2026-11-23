# login-bonus-2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | login-bonus-2 |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:19 JST） |
| Flag | `⟦answer:alpacahack-daily/login-bonus-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, stack-overflow, argv0, non-pie, info-leak |
| 問題URL | https://alpacahack.com/daily/challenges/login-bonus-2 |
| METIS run | `fceb11f947bb47489fed4eecea5a679d` |

## 概要

scanf("%[^\n]") による password[100] のスタックオーバーフローで argv[0] ポインタを g_flag (非PIE の固定アドレス) に上書きし、プログラム名として表示されるフラグを読み出す。

## 解析

printf の書式文字列は固定でフォーマット文字列バグは無い。しかし scanf が長さ無制限で、スタック上の argv[0] 要素まで届く。argv[0] は debug_report で '%s: ' の引数として表示されるため、g_flag の先頭アドレスを指すように書き換えると任意のアドレスの文字列をリークできる。非PIE なので g_flag のアドレスは固定。canary があっても、スタックを破壊する前に printf で出力されるため問題にならない。

## 解法

payload = p64(g_flag) * N + b'\n' (N は 60〜100 程度でスタック上の argv[0] を覆う)。出力の 'Auth NG' 行の先頭に g_flag の内容が現れる。ローカルは qemu 上で ⟦answer:alpacahack-daily/login-bonus-2.md:solution#1⟧ の leak を確認。

## 使用したスクリプト

- [login-bonus-2-solver.py](files/login-bonus-/login-bonus-2-solver.py)

## 学び・再利用できる手法

- argv[0] などスタック上のポインタを上書きすると、プログラム名を表示する箇所が任意文字列リークになる
- 非PIE ならグローバル変数のアドレスを直接スプレーできる
- オフセットが不明なときは同じ値を大量に撒く

- **argv[0] 上書きによる任意アドレス文字列リーク**（pwn）: スタックオーバーフローで argv[0] ポインタを目的の文字列アドレスに書き換え、progname を表示する処理や stack smashing ハンドラ経由で内容を出力させる。
  - 適用条件: 無制限の入力でスタック上位の argv 配列まで届き、対象アドレスが既知(非PIE)で、argv[0] が出力される。

## METISの記録

- 期間: 2026-11-23 19:58 JST 〜 2026-11-23 20:19 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:19 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,848 | `d734049f89b7b05985266f1d4ab9a5043f824fa9877f34ffaf5aa3770aade0e6` |
| 01-00-login-bonus-2.tar.gz | 3,664 | `915e4808ebe4a4cd8f0a5041d4e51bfd3288859be9b673f4ff753a983e34a10a` |
| .metis-derived/d4c5b18ccef846baa26ea93906d74aee.bin | 20,480 | `0576bde702e1c1ee448705d7300563eec8adc1903d83307da6ffd9fa33379465` |
| .metis-derived/0c0c63c22d804ac39453a4e89940a11b.bin | 16,752 | `80767cd58947bbc72e5e0a4e825c67392723a150b22f1b3a04de75db91748232` |
| .metis-remote/a49bab6be1aa427c8e52342d30e97a36.recv | 184 | `dd71d63a69b6bf3c3622483172b3ffc39db8733db28d37fdbca1583edfa6fcd1` |

### 接続先

- 34.170.146.252:11647

<sub>METIS writeup — 更新: 2026-11-23 20:19 JST</sub>
