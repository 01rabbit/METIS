# sandbox のエンジンに Apple container を足すかの評価（2026-11-30）

## 判断

**今は足しません。** Docker（OrbStack）をこれまでどおり使います。Apple container は、METIS の隔離設定のうち 3 つを守らせられません。METIS が使う操作の一部も動かず、性能は 4 項目すべてで Docker より下でした。

評価の前に、採用する条件を決めておきました。安全の条件は、制限がすべて効くこと。動作の条件は、METIS が使う操作がすべて動くこと。性能の条件は、4 項目すべてで失敗が 0 回で、中央値が Docker と同じか速いことです。今回はこのうち、安全と性能の条件を満たしませんでした。

## 条件

- 機材：Apple M5 Pro、メモリ 24 GB、macOS 27.2.1
- 比べたもの：
  - Apple container 1.7.1（release、a15b460）
  - Docker 29.8.2（OrbStack。カーネルは 7.2.12-orbstack）
- イメージ：`docker.io/library/python:3.12-slim`。両方のエンジンで同じものを使いました。
- 手順：`scripts/verify_apple_container.sh 10` を 1 回実行しました。METIS のリポジトリやデータベースには触れません。
  1. METIS が渡している設定（`Sandbox.command`、standard profile）を 1 つずつ渡し、受け付けるかを調べました。
  2. 受け付けた設定をすべて付けたコンテナの中で、制限が効くかを 14 項目で試しました。
  3. METIS が使う操作が動くかを試しました。
  4. 4 種類の処理を 10 回ずつ実行し、中央値を測りました。

## 結果：設定と制限

| 項目 | Apple container | Docker |
|---|---|---|
| 受け付けた設定 | 15 個中 10 個。`--security-opt`、`--pids-limit`、`--memory-swap`、`--ipc`、`--log-driver` は「Unknown option」で拒否。`--pull=never` も拒否 | すべて受け付けた（後述の注を参照） |
| ネットワークの遮断 | 効いた（lo のみ、接続は「Network is unreachable」） | 効いた |
| ルートの読み取り専用、uid 65534、権限が 0 | 効いた | 効いた |
| NoNewPrivs | **0（効かない）** | 1 |
| プロセス数の上限 128 | **300 本まで起動できた** | 126 本で止まった |
| /dev/shm（`--ipc=none`） | **存在する** | 存在しない |
| /work は実行できる、/tmp は実行できない | 効いた | 効いた |
| /work の容量 256 MiB | 効いた（256 MiB で書き込みが止まった） | 効いた |
| カーネル | 6.18.56（コンテナごとに別の VM） | 7.2.12-orbstack（全コンテナで共有） |

## 結果：METIS が使う操作

| 操作 | Apple container | Docker |
|---|---|---|
| `create -i` → `start --attach --interactive` で標準入力を渡す | 動いた | 動いた |
| `inspect --format={{.State.OOMKilled}}` | **`--format` を受け付けない** | `false` を返した |
| `rm -f` | 動いた | 動いた |
| 削除したあとの `inspect` のエラー文 | **`container not found`**（METIS は `no such object` か `no such container` を探す） | `no such object` |
| `version --format`（`engine_check` で使う） | **`version` コマンドが無い** | 動いた |
| `image inspect --format '{{.Id}}'` | **`--format` を受け付けない** | 動いた |

## 結果：性能（10 回の中央値、秒。失敗は両方とも 0 回）

| 処理 | Apple container | Docker | 起動分を引いた差 |
|---|---|---|---|
| 起動して終了（`true`） | 0.563 | 0.138 | — |
| CPU（sha256 を 200 万回） | 0.954 | 0.516 | 0.39 と 0.38。ほぼ同じ |
| tmpfs への書き込みと読み込み（200 MB） | 0.668 | 0.178 | 0.11 と 0.04 |
| amd64 のエミュレーション（sha256 を 20 万回） | 0.762 | 0.304 | 0.20 と 0.17 |

## 読み方

- **遅い主な原因は起動です。** CPU 処理そのものは、ほぼ同じ速さでした。Apple container はコンテナごとに VM を立ち上げるので、1 回あたり約 0.42 秒多くかかります。METIS は sandbox の呼び出しごとに新しいコンテナを作るので、この差がそのまま効きます。
- **比べた相手は OrbStack です。** Docker Desktop と比べていれば、結果は違ったかもしれません（推測）。「Mac では Apple container のほうが速い」という評判は、この計測では確かめられませんでした。
- **隔離の境界の強さは、Apple container のほうが上だと考えます（推測）。** コンテナごとに別のカーネルが動くからです。ただし、METIS が決めている制限のうち 3 つは効きません。
  - NoNewPrivs、プロセス数の上限、/dev/shm の無効化の 3 つです。
  - METIS の起動プログラムの中で `prctl(PR_SET_NO_NEW_PRIVS)` と `RLIMIT_NPROC` を設定すれば補える見込みはあります。ただし確かめていません。
- **操作の違いは、差を吸収する処理（アダプタ）を書けば埋められます。** 状態は JSON で読み取り、削除の確認には別の言い回しを使います。安全と性能の条件を満たさないので、今は書きません。

## 計測方法の不備と、その後の修正

計測のあと、スクリプトの 3 か所を直しました。直した版では、まだ計測していません。

- **`--memory-swap` を受け付けるかの確認**
  - 不備：単独で渡したので、Docker が「Memory limit を一緒に指定せよ」と拒否しました（exit 125）。そのため、続くテストでは Docker 側で swap が無制限のままでした。
  - 修正：`--memory=512m` と一緒に渡すようにしました。
- **メモリの確認**
  - 不備：確保した領域に書き込まなかったので、Docker 側では上限を超えたと判定されませんでした（exit 0）。Apple container 側は強制終了されました（Killed）。
  - 修正：書き込んで実際に使う形にしました。
  - 参考：METIS 本体は `--memory` と `--memory-swap` を一緒に渡します。CI の `sandbox` ジョブ（`test_real_engine_enforces_memory_limit`）では、Docker のメモリ上限が効くことを確認しています。
- **CPU の確認**
  - 不備：出力の最後の 1 行しか残さなかったので、`cpu.max` の行が消えていました。残ったのは `nproc` だけで、Apple container が 2、Docker が 15 です。どちらのエンジンでも判定できていません。
  - 修正：`cpu.max` と `nproc` を同じ行に出すようにしました。

いずれも、判断を変えるものではありません。

## 再評価の条件

Apple container の新しい版で、次の 4 つが揃ったら測り直します。

- `--security-opt=no-new-privileges`
- `--pids-limit`
- `--ipc=none`
- `inspect` の `--format`（または、同じことができる JSON 出力）

手順は、同じスクリプトを実行するだけです（`bash scripts/verify_apple_container.sh 10`）。
