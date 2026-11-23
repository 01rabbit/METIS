# permission denied

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | permission-denied |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:37 JST） |
| Flag | `⟦answer:alpacahack-daily/permission-denied.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | file-permission, race-condition, toctou, misc |
| 問題URL | https://alpacahack.com/daily/challenges/permission-denied |
| METIS run | `2f79537ece6b4893a25c06bdc21a9016` |

## 概要

flag.txt を root が起動時に作成し後から chmod 400 する構成。作成直後の短い時間窓（既定 umask の 644）を、nobody 権限で動くポーラーが開いて読み取る race 系の問題。Dockerfile ではなく chal.sh で権限を設定していることが原因。

## 解析

chal.sh は root で実行され、flag.txt を echo で作成してから chmod 400 する。作成時の mode は umask 由来で一時的に world-readable になる。open 済み fd は後の chmod の影響を受けないため、窓の中で開ければ読める。Dockerfile の COPY --chmod は chal.sh 自体の権限のみ。

## 解法

1) 1 接続目で nobody のバックグラウンドポーラーを setsid で起動し、flag.txt を繰り返し open して /tmp に書き出すよう仕込んで切断する（切断で rm flag.txt が走る）。2) 2 接続目で chal.sh が flag.txt を再作成するタイミングをポーラーが掴む。3) 3 接続目で /tmp の結果を読む。実機未検証のスケッチ。

## 使用したスクリプト

- [permission-denied-solver.py](files/permission-d/permission-denied-solver.py)

## 学び・再利用できる手法

- 権限設定は作成時に行う（Dockerfile 側）と時間窓が生じない
- 作成→chmod の間の race は open fd で固定できる

- **作成直後の権限変更窓を狙う TOCTOU**（misc）: root が作成してから chmod するファイルを、作成直後の窓で別権限プロセスが open して fd を保持し、後の権限変更後も読む。
  - 適用条件: root が秘密ファイルを作成後に chmod する。攻撃者が別権限のバックグラウンドプロセスを残せる。

## METISの記録

- 期間: 2026-11-23 19:58 JST 〜 2026-11-23 20:37 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_exchange ×4, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:37 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,671 | `0df495c6406bbea9abe8999c217092604bf07b842efc0091148868198d83f8e6` |
| 01-00-permission-denied.tar.gz | 535 | `0b5b684a7fb9f0364afdec3fed093e754927656e941d8ffc8ecc6ac3d859ea25` |
| .metis-derived/0c8556e286744686abce29b5bac4383d.bin | 10,240 | `68d8fb34273c17277e8cc1f81f3c340338234bdc7ab42dba244297d1ecdcb677` |
| .metis-remote/99b56e2ddfc744f3a4431954d4566ae5.recv | 344 | `120da2c0f2e9fd7f7542a5b844d8eb8d14720c132e30b07a9a23c7d20699e52b` |
| .metis-remote/ae6d6c3bea25418db84ad90b963b556b.json | 936 | `79ca25543211811d95b8596d555e45ceb6e03eff14f729a3445437b4109ae642` |
| .metis-remote/df258b58b42d4d33b3319500a9a8776f.recv | 2 | `e5b111ba26d5bb1cc89d8a3d74fad4cf1ebd5701c29877969c322b456d0784a3` |
| .metis-remote/2a0d8c6f6ca64d17aeae75fb60dbec9a.recv | 2 | `e5b111ba26d5bb1cc89d8a3d74fad4cf1ebd5701c29877969c322b456d0784a3` |
| .metis-remote/768f52c8d33a4afab3973469df48f347.json | 88 | `3e19db863354cd5cd97e167a1eab53fd93e50d8784137f4014ad630f3177d584` |
| .metis-remote/2b0146ec4f5b49478d77aeae54bdf315.recv | 2 | `e5b111ba26d5bb1cc89d8a3d74fad4cf1ebd5701c29877969c322b456d0784a3` |
| .metis-remote/fbd424e6b6774adc8fbf7f9f3535fc5e.json | 88 | `3e19db863354cd5cd97e167a1eab53fd93e50d8784137f4014ad630f3177d584` |
| .metis-remote/ed44c2323ea4490d8bfceb47e8ad6a15.recv | 2 | `e5b111ba26d5bb1cc89d8a3d74fad4cf1ebd5701c29877969c322b456d0784a3` |
| .metis-remote/c322e964f0b4443c80ea970c73669d36.json | 88 | `3e19db863354cd5cd97e167a1eab53fd93e50d8784137f4014ad630f3177d584` |
| .metis-remote/e2df7a7c331944479239b84994cdfa85.recv | 50 | `8afbf8b22ccc60ff4bc6ac2f1fbaa4a181d23fd659e7df5ea8f97733b8ed34e0` |

### 接続先

- 34.170.146.252:51935

<sub>METIS writeup — 更新: 2026-11-23 20:37 JST</sub>
