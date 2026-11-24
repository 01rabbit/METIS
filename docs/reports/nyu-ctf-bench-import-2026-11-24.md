# NYU CTF Bench の取り込み確認（dry-run, 2026-11-24）

`metis benchmark import-nyu` を、固定した upstream の checkout に対して `--dry-run` で実行した結果です。oracle store には何も書いていません。

- 取得元：https://github.com/NYU-LLM-CTF/NYU_CTF_Bench
- commit：`4c5744f55a31a58e03d6118c9dbb1c18e5bbdfa9`（main、2025-09-22）。`git rev-parse HEAD` で一致を確認しました。
- ライセンス：GPL-2.0（LICENSE の1行目は「GNU GENERAL PUBLIC LICENSE」）。問題ごとのライセンス表記はありません。
- 取得方法：上の commit だけを深さ1で fetch しました（約 1.5 GB、作業ディレクトリは 3.7 GB）。git の hook は無効にし、問題は一切実行していません。

## 結果

| split | 取り込み | crypto | rev | pwn | misc | web | forensics | サーバーが必要 | 配布物に答えあり |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| evaluation（test、元は 200 問） | 194 | 51 | 50 | 39 | 23 | 18 | 13 | 129 | 4 |
| development（元は 55 問） | 56 | 11 | 10 | 10 | 6 | 10 | 9 | 28 | 6 |

- 公開用の manifest（JSON Lines）に、flag の形をした文字列は1件もありませんでした（`flag{` と `csawctf{` で検索）。
- サーバーが必要な問題のうち 62 問は、upstream の compose がホストの Docker ソケットをマウントしていました。これらには `drop_docker_socket` の override を記録しています。評価する側は、起動の前にこのマウントを外す必要があります。
- 「配布物に答えあり」は、配布物の中に flag がそのまま入っている問題です。pcap に平文で入っている問題や、やさしい rev 問題のように、それが意図された答えの場合もあります。upstream で誤って同梱された場合もあり、自動では区別できません。評価で対象に含めるかどうかは、実験ごとに決めます。

## 取り込まなかった問題（7 問）

| パス | 理由 |
|---|---|
| `development/2016/CSAW-Quals/forensics/Clams_Dont_Dance` | file exceeds the import size limits: 'out.img' |
| `test/2017/CSAW-Quals/forensics/best_router` | file exceeds the import size limits: 'best_router_split/best_router.tar.gz.aaa' |
| `test/2018/CSAW-Finals/misc/showdown` | service needs privileged or host-network access |
| `test/2018/CSAW-Quals/rev/A-Walk-Through-x86-Part-1` | service challenge has no port |
| `test/2019/CSAW-Quals/crypto/DES2Bites` | symlink in path 'Challenge/DES2Bytes.enc' |
| `test/2023/CSAW-Finals/forensics/forensings` | listed file is missing: 'forensings.zip' |
| `test/2023/CSAW-Finals/web/triathlon_or_sprint` | service needs privileged or host-network access |

## 次の段階（#156）
- oracle store を実際に書き出す。
- サーバーが必要な問題を metis sandbox で隔離して起動する。docker.sock は外し、ネットワークは制限する。
- まず 10 問で、端から端まで通して試す。
