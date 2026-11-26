# silence

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | silence |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:17 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/silence.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, jail, tty, socat |
| 問題URL | https://alpacahack.com/daily/challenges/silence |
| METIS run | `ceaeb896dd1e4f78972c02bd581787d1` |

## 概要

jail.py は cat flag.txt > 入力[:10] を標準入出力すべて /dev/null で実行する。socat の pty,ctty,setsid で接続の pty が制御端末になっているので、リダイレクト先に /dev/tty を指定すると flag が接続に返ってきた。

## 解析

jail.py は run('cat flag.txt > ' + input(...)[:10], shell=True, stdin=DEVNULL, stdout=DEVNULL, stderr=DEVNULL) を実行する。サービスは socat TCP-L:1337,fork EXEC:'python jail.py',stderr,pty,ctty,setsid,echo=0 で動いていて、pty,ctty,setsid により TCP 接続に結び付いた pty がプロセスの制御端末になる。subprocess.run は新しいセッションを作らないので、子のシェルもその端末を持ち続ける。/dev/tty（8文字）は常に制御端末を指す。

## 解法

ワーカーは pty.fork と同じ run(..., DEVNULL×3) の呼び出しを再現した自作の pty ハーネスで、テスト用の flag が pty 側に出ることを確かめていた。/dev/tty と改行だけの silence.in を用意した。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。cat flag.txt > のプロンプトに /dev/tty が入ると、flag がソケット越しに返ってきた。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [silence.in](files/silence/silence.in)
- [sendfile.py](files/silence/sendfile.py)

## 学び・再利用できる手法

出力が /dev/null に向けられていても、プロセスが制御端末を持っていれば /dev/tty に書いて取り出せる。socat の pty,ctty の指定を見たら疑う。

- **標準出力を塞がれたプロセスから /dev/tty 経由で出力を取り出す**（misc）: /dev/tty はプロセスの制御端末を指すので、標準入出力が /dev/null でも、制御端末が接続の pty ならそこに書いた内容は相手に届く。
  - 適用条件: socat の pty,ctty,setsid などで接続が制御端末になっており、子プロセスが新しいセッションを作らない場合。リダイレクト先を短く指定するだけで済む。

## 参考

- https://alpacahack.com/daily/challenges/silence

## METISの記録

- 期間: 2026-11-26 17:10 JST 〜 2026-11-26 17:17 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:17 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 394,065 | `bba078a8609ecaaacf4d779d3c1c32858fe5cb2b5e84b549b075d99a49fb0a6d` |
| 01-00-silence.tar.gz | 714 | `6a142b5c86d608c18662ab45effb6789e59fe51bae5daf62b8ec7eb3fe248df7` |
| .metis-remote/adf56ad14c0f4b96adf75e53e29bc672.recv | 51 | `90d37fc327d4b04fcf267c75b534ee9799ad09a5aa1754e688d6eba736678ace` |

### 接続先

- 34.170.146.252:17583

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
