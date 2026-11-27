# METIS を別の場所・別の PC へ移す

METIS を別のフォルダや別の PC に移し、移す前と同じように使えるようにする手順です。移し方は 2 通りあります。

- **A. 環境ごと引っ越す**：run の履歴、MUNIN の技術カード、大会キュー、認証情報、answer vault、Claude Code のメモリーまで移します。普段はこちらを使います。
- **B. 新しく作る**：`git clone` から作り直します。履歴やカードは空の状態から始まります。

## 1. 何がどこにあるか

### チェックアウトの中

| 場所 | 内容 | git | A で移るか |
|---|---|---|---|
| `src/` `tests/` `docs/` `sandbox/` `integrations/` ほか | METIS 本体 | 管理対象 | 移る |
| `writeups/` | 大会ごとの Writeup と手法ナレッジ | 管理対象 | 移る |
| `.metis-state/` | run、判定履歴、仮説、技術カード（MUNIN）、大会キュー、配布ファイル、解析スクリプト、認証情報 | 対象外 | 移る |
| `.claude/`（skills、agents、commands） | Claude Code 用の METIS 連携 | 対象外（`integrations/claude-code` からコピー） | 移る（setup で作り直す） |
| `.claude/settings.local.json` | この PC 専用の設定（sandbox の許可ドメイン、除外コマンド） | 対象外 | 移る（パスは setup が直す） |
| `.venv/` `.metis-bootstrap/` `.metis-cache/` | Python 環境とキャッシュ | 対象外 | 移さない（setup が作り直す） |

### チェックアウトの外

| 場所 | 内容 | A での扱い |
|---|---|---|
| `~/.local/share/metis/answers.json`（または `$METIS_ANSWER_VAULT`） | answer vault（`metis writeup save` が保存した flag の平文） | `--with-vault` を付けると移る |
| `~/.claude/projects/<パスから作った名前>/memory/` | Claude Code がこのプロジェクトについて覚えたメモリー | `--with-claude-memory` を付けると移る。移行先のパスに合わせて置き直す |
| コンテナエンジン内の sandbox イメージ | 動的解析用のコンテナ | 移さない（setup が移行先の CPU 向けに作り直す） |
| uv が入れた Python 本体 | | 移さない（setup が入れ直す） |
| Claude Code の本体、ログイン、ユーザー設定 | | 移行先でインストールし、ログインし直す |
| `gh` のログイン | GitHub 操作用（このリポジトリは 01rabbit アカウント） | 移行先で `gh auth login` し直す |
| Claude in Chrome 拡張 | ブラウザ操作 | 移行先の Chrome に入れ直す |
| クラウドの routine（RemoteTrigger） | クラウドでの評価実行 | アカウントに紐づくので移行作業は不要 |
| 会社が配布する `~/.claude/CLAUDE.md` や managed-settings | 組織のポリシー | 移行先でも会社の配布に従う。METIS からは変更・複製しない |

## 2. 移行先に用意するもの

- **OS**：macOS か Linux。Windows では WSL2 の中で動かす。
- **python3**（3.8 以上）と **git**。プロジェクト用の Python 3.12 は setup が uv で入れる。
- **コンテナエンジン**：macOS は OrbStack、Docker Desktop、Colima、Podman のどれか。Linux は Docker Engine か Podman。動的解析（`metis sandbox`）に使う。
- **Claude Code**：インストールしてログインする。Linux で Claude Code の sandbox を使う場合は `bubblewrap` と `socat` も入れる。
- **任意**：`gh`（GitHub 操作）、Chrome と Claude in Chrome 拡張（ブラウザ操作）、OpenVPN 2.6 以上か Tunnelblick（VPN を使う大会）。
- **TLS を中継するプロキシの内側**では、そのプロキシの CA 証明書（PEM）を用意する。sandbox イメージの構築で使う。

## 3. A. 環境ごと引っ越す

### 3.1 元の PC で

```sh
cd ~/personal/METIS
python3 scripts/migrate.py pack --with-vault --with-claude-memory
# 例: ~/METIS-migration-20261125.tgz ができ、サイズと sha256 が表示される
```

- 書庫には `.metis-state`（認証情報を含む）、answer vault の flag、メモリーが入ります。書庫のパーミッションは 600 になります。
- **移送は USB メモリ、AirDrop、直結ケーブルなど、インターネットを通らない方法で行う。** クラウドストレージや匿名の共有サービスには置かない。
- 認証情報を移したくない場合は、先に `.venv/bin/metis web credential-retention --older-than-days 1` で対象を確認し、`--apply` で削除してから pack する（指定できる最小は 1 日なので、直近 1 日以内に登録した認証情報は残る）。

### 3.2 新しい PC で

```sh
cd ~/personal                      # 置きたい場所（元と違うパスでもよい）
tar xzf ~/METIS-migration-20261125.tgz
cd METIS
python3 scripts/migrate.py restore # answer vault とメモリーを、この PC のこのパスに置く
python3 scripts/setup.py --all     # 環境の作り直し（4 節）
# TLS を中継するプロキシの内側なら:
# python3 scripts/setup.py --all --ca-cert /path/to/proxy-ca.pem
```

- `restore` は、answer vault とメモリーを置いたあと、書庫から展開された `.migration-extras/` を削除します（flag の平文を残さないため）。移行先に同名のファイルがあれば上書きせずに知らせます。置き換える場合は `--force` を付けます。
- 移送が終わったら、両方の PC から書庫ファイルを削除します。

### 3.3 同じ PC の別の場所へ

```sh
mv ~/personal/METIS ~/work/METIS   # 隠しフォルダ（.metis-state など）ごと移す
cd ~/work/METIS
python3 scripts/setup.py --all
```

Claude Code のメモリーはパスごとに保存されます。移した先でも使う場合は、移動前に `pack --with-claude-memory` で書庫を作り、移動後に書庫から `.migration-extras/` だけを取り出して `restore` するか、`~/.claude/projects/` の下のディレクトリを新しいパスの名前に変えます（`/` と `.` などの記号を `-` にした名前。例：`/Users/me/work/METIS` は `-Users-me-work-METIS`）。

## 4. `python3 scripts/setup.py --all` がすること

1. `.venv` が別の場所で作られたものなら削除し、この場所で作り直します（`--dev` 相当のテスト用ツールも入れます）。
2. `.metis-state` の古い絶対パスを、移動しても使える相対パスに書き換えます。
3. `integrations/claude-code` を `.claude/` にコピーします。`.claude/settings.local.json` の除外コマンドの絶対パスを今の場所に合わせ、許可ドメインはそのまま残します。
4. コンテナエンジンに sandbox イメージがなければ作ります。エンジンが止まっている場合はスキップし、その旨を表示します。`--ca-cert` を付けると、プロキシの CA を構築中の pip だけに信頼させます（イメージには残りません）。
5. Ghidra 12.1.4 を導入し、Claude Code に pyghidra-mcp を登録します（既定。`--no-ghidra` で省略）。配布物は SHA-256 を照合してから展開し、置き場所は `~/.local/share/metis/ghidra` です。`--ghidra-dir`、`METIS_GHIDRA_DIR`、または同じ版を指す `GHIDRA_INSTALL_DIR` で変えられます。macOS の Apple Silicon では逆コンパイラをその場でビルドするので、Java 21 と Command Line Tools が要ります。同じ名前の MCP 登録が既にあれば、そのまま残します。
6. `metis doctor` で準備状態を表示します。

何度実行しても問題ありません。`./start` も、`.venv` が別の場所で作られたものだと気づくと自動で setup を実行します。

## 5. B. 新しく作る（履歴を移さない場合）

```sh
git clone https://github.com/01rabbit/METIS.git && cd METIS
python3 scripts/setup.py --all
```

このあと、6 節の Claude Code の設定を行います。MUNIN の技術カードと run の履歴は空の状態から始まります。

## 6. Claude Code の設定

`.claude/settings.local.json` はこの PC 専用の設定で、git では管理しません。A で移した場合は、そのまま引き継がれます。B で作った場合は、次の内容から始めます。

```json
{
  "sandbox": {
    "network": { "allowedDomains": [] },
    "excludedCommands": [".venv/bin/metis sandbox *", "./.venv/bin/metis sandbox *"]
  }
}
```

- `excludedCommands`：`metis sandbox` だけを Claude Code の sandbox の外で動かし、コンテナエンジンに届くようにします（METIS 自身がコンテナを隔離します）。`setup.py --claude-code` が絶対パス版を追加します。
- `allowedDomains`：解く大会の採点サイトと問題サーバーを足します（例：`ksnctf.sweetduet.info`）。
- answer vault：Claude Code の sandbox は既定の保存先（`~/.local/share/metis/`）に書けません。`METIS_ANSWER_VAULT` を書き込める場所（チェックアウトの外）に向けるか、そのディレクトリを `sandbox.filesystem.allowWrite` に足します。

このファイルとユーザー設定（`~/.claude/settings.json`）は Claude が編集できないようになっているので、本人が編集します。

## 7. 移した後の確認

```sh
.venv/bin/metis doctor                 # "ready": true
.venv/bin/metis sandbox status         # image_present: true、image_stale: false
.venv/bin/metis codex board            # 以前の run が一覧に出る（A の場合）
.venv/bin/metis memory search "pcap"   # 技術カードが返る（A の場合）
.venv/bin/python -m pytest -q          # 任意：テストが通る
```

- Claude Code をこのフォルダで起動し、`/ctf` が使えること、METIS の subagent（`ctf-web` など）が見えることを確かめます。
- A でメモリーを移した場合は、Claude Code に「覚えていることを教えて」と聞くと、以前のメモリーを読んでいることが分かります。
- `metis sandbox status` が `engine_available: false` で、エラーに `permission denied` とある場合は、Claude Code の sandbox がコンテナエンジンのソケットを止めています。6 節の `excludedCommands` を確認します。

## 8. Linux（Kali など）に移す場合

- x86_64 の Linux では、x86 の ELF を QEMU なしでそのまま sandbox で動かせます。Apple Silicon の Mac では QEMU 経由になり、gdb は QEMU の gdb stub 経由、ltrace は使えません。
- Docker Engine は、利用者を `docker` グループに入れるか rootless で使います。`metis sandbox status` で `engine_available: true` を確かめます。
- Claude Code の sandbox を使う場合は `bubblewrap` と `socat` を入れます。
- それ以外の手順（pack、restore、setup）は macOS と同じです。
