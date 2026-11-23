# pacapaca sc

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | pacapaca-sc |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:21 JST） |
| Flag | `⟦answer:alpacahack-daily/pacapaca-sc.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, shellcode, seccomp, ORW |
| 問題URL | https://alpacahack.com/daily/challenges/pacapaca-sc |
| METIS run | `57852c1357ac4dd6b0c6292c09900e83` |

## 概要

mmapしたRWX領域にread()した任意シェルコードを実行するが、seccompでread/write/open/openatのみ許可。open+read+write(ORW)で/flag.txtを出力する。

## 解析

seccompのホワイトリストにopen/openat/read/writeが含まれるため、execveは不可でもファイル読み出しは可能。flagは/flag.txtに配置(Dockerfile)。

## 解法

banner 'paca?'後にORWシェルコードを送信: openat(-100,'/flag.txt',0) -> read(fd,rsp,0x100) -> write(1,rsp,n)。パス文字列はシェルコード末尾に置きlea rsi,[rip+off]で参照。pwntools不要の生バイト列で実装(solvers/pacapaca-sc.py)。

## 使用したスクリプト

- [pacapaca-sc-solver.py](files/pacapaca-sc/pacapaca-sc-solver.py)

## 学び・再利用できる手法

- seccompが許すsyscall集合を確認し、ORWで足りるか判断する
- アセンブラが無い環境用に手組みバイト列を用意しておく

- **seccomp制限下のORWシェルコード**（pwn）: open/openat/read/writeのみ許可されたsandboxでファイルを読み出して標準出力へ書く。
  - 適用条件: 任意シェルコード実行可能、flagのパスが既知、openatまたはopenが許可されている

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:21 JST
- 使用アクション数: 11（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:21 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,582 | `375bdd0fd69b269bb34f848fccc6a5a8a4af13798f13105f773be51f89405b1a` |
| 01-00-pacapaca-sc.tar.gz | 3,916 | `1d41e8cd1841294faac57d0a61aeaf1a2d847d15152127a50ee4045000598e08` |
| .metis-derived/4f72d2c659084f52bebb16dda9811276.bin | 30,720 | `ea1a77d7e11eb77b084a44255ddea1b803b645ce2a65a97ccce8687012ca5294` |
| .metis-derived/c781d2aeba5642f7bc66aa4eef3a9488.bin | 16,192 | `5c9b783e0efe22ac08d02739469427efe4869fcd7f021eaac95dfb2b20b2cb40` |
| .metis-remote/36dacea80dad4bfcad7cd23e8b82cb50.recv | 110 | `9fa4483ebd179a5405cad0ec1f57466607ff6802ff6a4b8a0037d98258fc6fd7` |

### 接続先

- 34.170.146.252:41221

<sub>METIS writeup — 更新: 2026-11-23 20:21 JST</sub>
