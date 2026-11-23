# permission denied 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | permission-denied-2 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:38 JST） |
| Flag | `⟦answer:alpacahack-daily/permission-denied-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | linux, permission, directory, privilege-escalation |
| 問題URL | https://alpacahack.com/daily/challenges/permission-denied-2 |
| METIS run | `f2d95565b8fd4c798c1a469d900d9efc` |

## 概要

socat が接続ごとに root で `bash chal.sh` を実行し、chal.sh は alpaca 所有のディレクトリ /home/alpaca に置かれている。alpaca のシェルから chal.sh を別名に移して自作スクリプトに差し替えると、次の接続で root がそれを実行するので、元の chal.sh（フラグを echo する行を含む）を表示させられる。

## 解析

Dockerfile は `useradd -m alpaca` 後に WORKDIR /home/alpaca で `COPY --chmod=400 chal.sh ./` し、CMD は root の socat で `bash chal.sh` を fork 実行する。chal.sh と flag.txt は root:400 だが、ディレクトリ /home/alpaca は alpaca 所有（sticky なし）なので、alpaca は中のエントリを rename・作成できる。ファイル本体は読めなくても、root が相対パスで次に実行するスクリプトを差し替えられる。

## 解法

1. 1回目の接続（alpaca のシェル）で実行:
```
mv chal.sh orig.sh
printf 'cat /home/alpaca/orig.sh\n' > chal.sh
```
2. 2回目の接続で socat が root として `bash chal.sh` を実行し、orig.sh の内容（`echo Alpaca{...} | install ...`）が表示される

## 学び・再利用できる手法

- ファイルのパーミッションだけでなく、親ディレクトリの所有者と書き込み権限を確認する
- 特権プロセスが繰り返し相対パスで実行するファイルが低権限ユーザーの書けるディレクトリにあると、差し替えで権限昇格になる

- **書き込み可能ディレクトリ内の特権スクリプトを差し替える**（misc）: root が接続やジョブごとにスクリプトを実行し、そのスクリプトが低権限ユーザー所有のディレクトリにある場合、ファイル自体が読めなくても rename して同名の自作スクリプトを置ける。次回の実行で root 権限のコマンドが動く。
  - 適用条件: 特権プロセスが繰り返し同じパスのスクリプトを実行し、その親ディレクトリに低権限ユーザーが書き込める（sticky bit なし）

## METISの記録

- 期間: 2026-11-23 19:58 JST 〜 2026-11-23 20:38 JST
- 使用アクション数: 13（official_flag_submission_browser ×1, read_only_artifact_analysis ×10, remote_service_exchange ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:38 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 394,625 | `7e068269a74ebf9ce0b4d65c7fd38544b643b88b3d6e82764ec9a94170f1c743` |
| 01-00-permission-denied-2.tar.gz | 549 | `9f3ed98879d0c837be336349f42fad293cfe096ab4e00d4489dee08dac9545a5` |
| .metis-derived/086a4b2d70ad41e2b261447547cb8f2a.bin | 10,240 | `181ec061063cf3e53ef5e8bab1ab6230c5b0597598ccae53ebe52f64d65eade8` |
| .metis-derived/7846aa28f8c94cd08bd1efd20d900314.bin | 10,240 | `181ec061063cf3e53ef5e8bab1ab6230c5b0597598ccae53ebe52f64d65eade8` |
| .metis-remote/f2c12df281f4471c9081e5fec6a8a647.recv | 888 | `a582e4d8c5703a0ef2449b2828e3bec5556ac5ccddaeeb9de7928bc7e4fccbc3` |
| .metis-remote/57751a0b188d47ee9a923f2ebd16d1d2.json | 2,096 | `0ee802dd403fda5e5ba60c8c8e41beb7b1d011ab16e1e66f6f9181c04cbe952d` |
| .metis-remote/4446ea33b7d448c296e3c91bcae8afce.recv | 131 | `3ae937d4134d2c97f5a2466b665d8f1a6fa9e7304b84e9628d1d3f8ab0abd2e6` |
| .metis-remote/49302980cd8b407c977516a554d1c134.json | 290 | `4dce2766cfef27aa48132ba53b2e37e31e89b32ef23e303f79153103b57de4d9` |

### 接続先

- 34.170.146.252:20732

<sub>METIS writeup — 更新: 2026-11-23 20:38 JST</sub>
