# no win func

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | no-win-func |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 08:24 JST） |
| Flag | `⟦answer:alpacahack-daily/no-win-func.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, ret2libc, ret2gets, gets, libc-identification |
| 問題URL | https://alpacahack.com/daily/challenges/no-win-func |
| METIS run | `762910c5cd9049b4ad635e2e3954b231` |

## 概要

PIE・canary 無しの main で gets(buffer[64]) の stack overflow。printf の実アドレスが表示されるが libc は配布されない。pop rdi gadget を使わず、gets 直後の rdi が _IO_stdfile_0_lock を指すことを利用した ret2gets で gets(lock) → system(lock) を呼んで shell を取った。

## 解析

main は push rbp; sub rsp,0x40; lea rax,[rbp-0x40]; gets; leave; ret なので return address までは 72 バイト。Dockerfile は ubuntu:24.04 を digest 固定しているが libc 版は不明。Ubuntu の libc6 2.39-0ubuntu8〜8.12 を取得して比べると、printf 下位 12 ビット 0x100 の版は 8.4〜8.12 だった。system(0x58750) は共通だが pop rdi gadget と /bin/sh の位置は版ごとに違い、どの組み合わせでも stack smashing で落ちた（実際の版は入手できなかった 8.10/8.11 と推定）。gets は 0x87080 か 0x87160 の 2 通りしかない。

## 解法

1) 表示された printf から base = leak - 0x60100。2) payload = 'A'*72 + gets + system。main から戻った時点で rdi は gets が最後に unlock した _IO_stdfile_0_lock。3) 2 回目の gets に b'/bin' + b'0' + b'sh\0' を送る。lock 構造体の cnt 下位バイトが unlock で 1 減り '0'→'/' になって "/bin/sh" ができる。gets は rdi を保ったまま戻るので system("/bin/sh")。4) cat /flag*。gets=0x87080 で成功した。

## 使用したスクリプト

- [no-win-func-solver.py](files/no-win-func/no-win-func-solver.py)

## 学び・再利用できる手法

- libc が配布されず版が絞り切れないときは、版ごとに位置が揺れる gadget より、関数シンボルだけで組める ret2gets を先に試す
- printf の下位 12 ビットだけでは版を一意に決められない。同じ下位ビットでも gadget 位置は違う
- stack smashing detected が出たら ROP 自体は走っており、飛び先の gadget がずれている

- **ret2gets: gets then system via _IO_stdfile_0_lock left in rdi**（pwn）: gets から戻った直後の rdi は _IO_stdfile_0_lock を指す。return address を gets, system と並べ、2 回目の入力に '/bin' + chr(ord('/')+1) + 'sh' を送ると unlock の cnt 減算で "/bin/sh" になり、system(lock) で shell が取れる。pop rdi gadget も /bin/sh 文字列のオフセットも要らない。
  - 適用条件: gets による stack overflow、canary 無し、libc 関数アドレスの leak（gets と system のオフセットさえ合えばよい）、glibc 2.34 以降。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 08:24 JST
- 使用アクション数: 29（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×21, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 08:24 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,955 | `e1eeccc9d184b35745e856eb3001d1a21d5061e638bd35834e52b885d694f812` |
| 01-00-no-win-func.tar.gz | 3,383 | `d07be7c6b38e97bd2b37808d345ea446dbc6da7d8accf8defe6781be8ca5e9c4` |
| .metis-derived/fa3c1672131a42f9ad53d1879328108b.bin | 30,720 | `6dc1400bf15332bc16887f5113c1ff00404d784408d481eb22d6623b8d98d009` |
| .metis-derived/24e5d7f2d0ed49399790758556ee9e4e.bin | 16,160 | `acb74ba7998d3a0ff36fb63f6464ed4c850d74752ee9a435965f24802b6f230a` |
| .metis-remote/9c3f5d2957404ab1816a1ebe0cc10fbe.recv | 51 | `69e2c50b4921b327594e082939aba6296d1ae779dd02fa394bdba4e617ddc25c` |
| .metis-remote/66ee282a00b3483993c19e23574b7d3e.recv | 51 | `a2ba3fab5ef5c7443eea5ee03eb1aa2bff4b773d86fff75bf423e56ca560a6fe` |
| .metis-remote/b6aec1bdf65140ae85bb5915c01864b5.recv | 51 | `02399cca61f911e3e3ebfea42a242ab21888665fbefab47c1965a966bb2ce2ff` |
| .metis-remote/1d5a9db0f07045f390792b9bcea49ee3.recv | 51 | `c696bc7190d2a7735b50db889aed65551f0d36894e408fbbc3fd0616f28a1602` |
| .metis-remote/b46206137b9c40c49b9d9b6cea309d68.recv | 51 | `c93637f3e8477fd2fd13fe92225d1a5d04e7cb0b0bbc00e343e52b50e58bc3b2` |
| .metis-remote/9ed5f99097cd474aa994af1532a2c1e1.recv | 51 | `3acf850a00e07c91d154079d19eb1de405ddf47d2b9b13bab13811068d08c555` |
| .metis-remote/a46b31bf260243b6b9594b54b1973478.recv | 51 | `d15ab3b8f90debdfefa65df3c5ea23bc3b2884b5144b38ac4999fe96d49cbf79` |
| .metis-remote/30dc39731d844368b302c309a0b58281.recv | 51 | `3041e8b252f6217949c44fb3524e201b9dd05ff0153d58d469934623b92582f2` |
| .metis-remote/559c8dba1db84cf0a8057e6ce31e5043.recv | 51 | `d8bd8a6fa9bfde8f9ebeee19fd17e9334f61de9e82ef7ac980e8e8d7853e6ac2` |
| .metis-remote/837c183b31384f8a9c7db37bed6eedd5.recv | 51 | `514559e9b4b6c016d2dbbfac9be64153c9a15d68c65fe4d67f70939b31774515` |
| .metis-remote/165878aee1d846e7832bd1e1569f0ed8.recv | 51 | `c0dc772b375861dc4e4e98ded948aca5219766340a60b8a9d5f7a360ca660e92` |
| .metis-remote/ab605dd344344209973524557914cd61.recv | 51 | `d91cee13aa409e074ccccbd9843781ecb8bb35ae13ca5ac26b0a134aea68937d` |
| .metis-remote/e65ab737742042d9b186ce0096167903.recv | 95 | `8e97a3b59def474c5394dd401dfb40e6db5793ecc4e9142f5dea55cffe66ee0e` |
| .metis-remote/31286c91da6c4014ad43e8a6a1dfb6d3.recv | 95 | `d8353024212e5da42c699c5bc4dc54119110d0cf627e10b908bc54b5f8c0fff2` |
| .metis-remote/19dfa1f87e8b4de28aa241bcda7bd853.recv | 87 | `2a92dab3fc1b6bf3e711981b153573dbd9b8bdfafbd39ab1e4a346dd7907e086` |
| .metis-remote/1836c28f4c9f4c228793606ac39138d5.recv | 51 | `b544349576e8b784dffa927d2ab518d631511c280ae5a5e647ead286aa9aa2e3` |

### 接続先

- 34.170.146.252:58303
- 34.170.146.252:25069

<sub>METIS writeup — 更新: 2026-11-24 08:25 JST</sub>
