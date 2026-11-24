# chmod-swapper

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | chmod-swapper |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:27 JST） |
| Flag | `⟦answer:alpacahack-daily/chmod-swapper.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | file-permission, chmod, setuid, toctou-free, privilege-escalation, misc |
| 問題URL | https://alpacahack.com/daily/challenges/chmod-swapper |
| METIS run | `3568e40d478b4b4d953902eba2249467` |

## 概要

root で動くサーバが入力された 2 つのパスの mode を入れ替えてから nobody の sh を起動する。拒否リストは /flag.txt などを文字列で弾くだけなので、root 所有の sh に setuid の mode を移植すれば、nobody の起動でも euid 0 のシェルになり flag を読める。

## 解析

mode 入れ替えは chmod(A, mode_B) と chmod(B, mode_A) で行われ、パスは resolve() 後の値で判定される。禁止対象は /flag.txt、/tmp、/var/tmp、/dev、/proc、/run/lock だけで、setuid 付きの通常ファイル（/usr/bin/su など）は指定できる。A に /bin/sh（root 所有 0755）、B に /usr/bin/su（4755）を渡すと、sh が 4755 になり su の mode が 0755 に戻る。その後 runuser -u nobody で sh を起動すると、ruid は nobody でも euid は root のままになる。

## 解法

1. A=/bin/sh（dash に解決される）、B=/usr/bin/su を入力する。2. サーバは mode を入れ替え、runuser -u nobody -- sh -i を起動する。3. シェル上で `id; cat /flag.txt` を実行する。ソルバは prompt 待ちの後にコマンドを送り、出力から flag 形式の文字列を抽出して stderr に出す。主要部分: send('/bin/sh\n/usr/bin/su\n'); read_until(b'$ '); send('id; cat /flag.txt; echo __END__\n')。サンドボックス（nobody 実行）で swap の mode 変化のみ確認した。setuid シェルで euid が 0 になる部分は本番インスタンスでの確認が必要。

## 使用したスクリプト

- [chmod-swapper-solver.py](files/chmod-swappe/chmod-swapper-solver.py)

## 学び・再利用できる手法

- chmod は mode のみを入れ替えるので、setuid ビットを持つ既存バイナリを別の root 所有ファイルへ移すだけで権限昇格できる。
- パスの拒否リストは内容を守れない。mode の由来として使える場所を広く列挙して確認する。

- **mode 入れ替えで root 所有シェルに setuid を移植する**（misc）: root が chmod(A, mode_B) と chmod(B, mode_A) を行うサービスでは、A に sh、B に setuid の通常ファイルを指定して A を 4755 にできる。その後の低権限シェルが setuid のシェルとして root の euid で動く。
  - 適用条件: root が任意パスの mode を入れ替えてから低権限でシェルを起動する。入力パスが拒否リストの文字列判定だけで守られ、setuid の mode を持つ既存ファイルを指定できる。
- **拒否リストを resolve 後のパスで判定する前提の確認**（misc）: resolve() で symlink を解決した後の文字列だけを禁止リストと照合する場合、禁止対象の inode を別名で指す経路（hardlink、race など）が無いか確認する。今回は race の足場が無く、mode 移植の方が単純だった。
  - 適用条件: 入力パスが resolve されてから chmod まで同じ文字列で扱われる。事前に書き込み可能なディレクトリや別名が無い。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:27 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,024 | `3f1ab4499d945a9e26ef6a339a43cf631afdf70f3e65e235fb3226f890ec78aa` |
| 01-00-chmod-swapper.tar.gz | 838 | `28a7eb95eb8978c53fdede02def5be2296e6ad6670841da7edb469de3dd5f02a` |
| .metis-derived/1cb67bca2f8d4b8084dfb2602f4a0ea5.bin | 10,240 | `3bef46d6580bc193bc96a7b45fc61c9b13d7024f53f8dcda78035a1ee21fb78e` |
| .metis-derived/b488985c755b440b88ed1537e893f552.bin | 625 | `24bbf1c34d4ce92244b734c0c12dfe1dd0e2be291de104819df8e4927d9ec800` |
| .metis-remote/1584b4174aa14637834f49e6aee5f5de.recv | 215 | `583308cca2e30f4bdf9653f153179714568e8f05bd57f50ec9740541a3533c62` |
| .metis-remote/4082046bebd84817b3e8049292508f29.recv | 179 | `c122d1a5882286505e52a961f59aef249568550bf51fe94e217d70dff1ea3514` |

### 接続先

- 34.170.146.252:23607

<sub>METIS writeup — 更新: 2026-11-24 12:27 JST</sub>
