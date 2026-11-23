# Long Long Flag Printer 2026

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | long-long-flag-printer-2026 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:09 JST） |
| Flag | - |
| タグ | socat, pty, sigint, timing, misc |
| 問題URL | https://alpacahack.com/daily/challenges/long-long-flag-printer-2026 |
| METIS run | `1b02ee8245d94f9286eb476c7a11f0bb` |

## 概要

1文字出力するごとに os.system(f"sleep {i}") で待つため、1024文字を読むには約145時間かかる。サービスは socat の pty（ctty, setsid）で動くので、接続から \x03 を送ると端末の INTR で SIGINT が前面プロセスグループに届く。os.system は子の実行中に親の SIGINT を無視するため、sleep だけが終わって次の文字がすぐ出る。約5分で全文を読めた。

## 解析

Dockerfile は `socat -T5 tcp-listen:1337,fork exec:'python server.py',stderr,pty,ctty,setsid,echo=0`。pty が制御端末になるので、受信した 0x03 は ISIG により SIGINT になる。C の system() は子の実行中に呼び出し元で SIGINT/SIGQUIT を無視するため、Python は KeyboardInterrupt にならず sleep だけが止まる。一方、Python が print 中など system() の外にいるときに SIGINT が届くとプロセスごと終わる（待ち時間 0.2 秒では途中で切れた）。また -T5 により無通信が5秒続くと切断される。flag 自体に文字列 `^C` が6回含まれており、echo=0 なので受信した `^C` は送った Ctrl-C のエコーではなく本物の flag の文字だった。 （flag は 1024 文字で METIS の write-up の上限 512 文字を超えるため、この write-up には保存していない。公式判定では正解。）

## 解法

1. 受信が 0.25 秒途切れたら \x03 を1バイト送るソルバーを `metis remote pipe` で動かす（送信は sleep が始まった後になる）。
2. 受信は合計 1024 バイトで、最後の `}` まで届いたところで終了した。
3. 最初はソルバーで `^C` を除去してしまい 1012 文字になった。echo=0 であることと、受信がちょうど 1024 バイトであることから `^C` も flag の一部と判断し、受信データをそのまま提出した。

```python
while True:
    ready, _, _ = select.select([IN], [], [], 0.25)
    if ready:
        buf += os.read(IN, 4096)
        if len(buf) >= 1024 and buf.endswith(b'}'): break
        continue
    os.write(OUT, b'\x03')  # interrupt the running sleep
```

## 使用したスクリプト

- [long-long-flag-printer-2026-solver.py](files/long-long-fl/long-long-flag-printer-2026-solver.py)

## 学び・再利用できる手法

- socat の pty,ctty で動くサービスは、制御文字（^C, ^Z, ^\\）が端末シグナルになる
- system() 実行中は親が SIGINT を無視するので、子だけを止められる
- 受信データを「ノイズ」として加工する前に、エコー設定と長さの制約で本物の出力か確かめる

- **pty 経由のサービスに Ctrl-C を送って子プロセスの sleep だけを止める**（misc）: socat の pty,ctty で動くサービスに 0x03 を送ると、端末の INTR で前面プロセスグループに SIGINT が届く。親が os.system()/system() で子を待っている間は親が SIGINT を無視するので、子（sleep 等の長い待ち）だけが終わり処理が先へ進む。親が system() の外にいる瞬間に送ると親ごと終わるため、出力が止まってから少し待って送る。
  - 適用条件: サービスが pty を制御端末として起動されている（socat pty,ctty,setsid など）。長い待ちが外部コマンド（system/subprocess）で実装されている
- **端末のエコー設定と長さの制約で、受信データ中の制御文字表記が本物か判定する**（misc）: 受信データに `^C` のような表記が混じっても、すぐにエコーとして除去しない。pty の echo 設定（echo=0 ならエコーは出ない）と、既知の長さ制約（assert len(flag)==N など）を照合すると、送った入力のエコーか本物の出力かを判定できる。
  - 適用条件: pty 経由のサービスに制御文字を送っている。出力の長さや形式に既知の制約がある

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 23:09 JST
- 使用アクション数: 18（official_flag_submission_browser ×1, read_only_artifact_analysis ×14, remote_service_solver_pipe ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:09 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,594 | `4d8b49bf50b356490fb3f4fc6a8d1b73d8319863f3fb92a063eb67d8586df043` |
| 01-00-long-long-flag-printer-2026.tar.gz | 595 | `5eeecb1a317eb851961c05b3a421b167eacd6b1a03767fa70eb4b1617c060949` |
| .metis-derived/766b6186fb484b96a8aaf36563862a83.bin | 10,240 | `68678a5ace3f756366d35875752d293ce7a7baa86a1157c2f79733dd69a64099` |
| .metis-derived/214246d697dd4705806b03f46ec98e6c.bin | 10,240 | `68678a5ace3f756366d35875752d293ce7a7baa86a1157c2f79733dd69a64099` |
| .metis-remote/b94a026bb4cd4a46afdda4a36ff14abc.recv | 1,024 | `0756a0d35b3cb0264f3942529ffcd1ef0b6c1c7b53da66c5885b8c814b08bd8e` |
| .metis-remote/5906f91bf7ab4b6fa71cd59eed5e1b2e.recv | 883 | `466b8995dc0f6a19575e5f1cef991b6029482871b6bd769afd7265855e3d7506` |
| .metis-remote/57f84664144a449a8c7f0aad4e594ad0.recv | 209 | `abf48e1387ee4a61cc5c52425a7f796ab89cbb02cb1c2f34c40522e6dfa799dc` |

### 接続先

- 34.170.146.252:60834

<sub>METIS writeup — 更新: 2026-11-23 23:09 JST</sub>
