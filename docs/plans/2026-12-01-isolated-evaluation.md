# 隔離した評価環境の計画（#244、2026-12-01、案 1）

## 0. 目的と範囲

- **目的**：答えに当たるものを、solver の過程から**技術的に**読めなくした評価環境を作ることです。その環境で、次の 2 つを行います。
  - 新しい 10 問の held-out を走らせ、報告する。
  - 比べるための 28 問の評価セットを決めて固定する。
- **範囲外**：
  - 解答の能力を測ること（#245）。
  - 正解の数を目標にすること。#244 は、正解の数の下限を求めていません。

## 1. 事実（今あるもの）

- **batch runner**（#235、`src/metis/benchmark_batch.py`）
  - held-out の batch、手数と時間の上限、再試行、取り消し、記録の固定（checkpoint）があります。
  - 答えは、run には SHA-256 の commitment としてだけ渡ります。判定は `codex submit` が行います。
  - oracle store（`~/.local/share/metis/benchmark-oracles.json`）が、checkout、状態ディレクトリ、METIS の checkout の外にあることを、batch を作るときに確かめています（`check_oracle_location`）。
- **#237 の run1**（10 問、すべて正解）
  - solver は、HUGIN と同じ OS の利用者で動く Claude Code の subagent でした。
  - 読み取りの制限は指示だけでした。監査（127 回の呼び出しで 0 件）は、指示を守ったことを示すだけで、読めなかったことは示していません。
  - run2（種 20261201）は、割り当てまで済ませたあと、隔離の操作に必要な判断ができなかったため取り消しました（手数 0）。
- **Codex 用の OS 隔離**（`src/metis/core/codex_isolation.py`）
  - macOS では Seatbelt、Linux では bubblewrap を使います。
  - 保護した場所（既定では home）の読み書きを拒否し、1 回の turn ごとの一時ディレクトリだけを許します。
  - 外への通信は、モデルの API の許可リストを持つ CONNECT proxy だけを通します。
  - 自己試験（`self_test`）があります。保護した場所にある sentinel が読めないこと、一覧も取れないこと、外に書けないこと、直接の通信ができないこと、許可していない host への proxy 越しの通信も拒否されることを確かめます。
  - Seatbelt の profile は、Codex の turn に合わせて子プロセスの生成も拒否します。solver が自分のスクリプトを動かすには、別の profile が必要です。
- **Codex specialist の経路**（`codex_specialist.py`）：solver は「意図（intent）」だけを返し、run への操作は制御側（`AgentScheduler.intent`）が行います。solver は DB に触れません。

## 2. 守るもの（脅威のモデル）

**solver の過程（solver が起動する子プロセスを含む）から、読むことも一覧を取ることもできないようにするもの**

| 対象 | 例 |
|---|---|
| 答え | oracle store、答えの保管庫、データセットの checkout（flag ファイルを含む） |
| 制御側の状態 | `.metis-state/`（run の DB、ほかの run の作業ディレクトリ、スナップショット）、batch の表 |
| ほかの solver | ほかの run の turn ディレクトリ、エージェントの会話記録（`~/.claude` など） |
| 通信 | モデルの API 以外への接続（Web、write-up の検索） |

**solver に許すもの**

- 自分の run の turn ディレクトリでの読み書き
- 制御側が書き出した、その run の配布物のコピー
- 道具：python3、システムの基本コマンド、METIS の sandbox の Docker を制御側を通して使うこと
- 制御側への問い合わせの口（3 節の仲介）
- モデルの API への通信

**残る危険（主張しないこと）**

- カーネルや Seatbelt からの脱出
- モデルが問題を記憶していること（事前の露出）
- モデルの API に送る内容

## 3. 設計

### 3.1 構成

```
制御側（HUGIN / batch runner、利用者 A の通常の権限）
  ├─ run の DB、oracle store、checkout（solver からは見えない）
  └─ 仲介（broker）：run ごとの Unix socket を turn ディレクトリに置く
        ↑ JSON の要求（その run の範囲だけ）
solver の過程（OS の隔離の中）
  └─ Claude Code の headless（`claude -p`）、または Codex、を turn ディレクトリで起動
```

### 3.2 仲介（broker）

- 制御側が、割り当てた run ごとに 1 つ起動します。socket は turn ディレクトリに置きます。
- **run の範囲**：broker が受け付けるのは、制御側が割り当てた run だけです。run の ID は broker の起動時に制御側が決めます。solver が渡す ID は使いません（#246 のオーナーのレビューの条件）。
- **受け付ける操作**：
  - `context`：問題文と配布物の一覧。commitment は出しません。
  - `artifact`：配布物の読み取りと、turn ディレクトリへの書き出し。
  - `sandbox`：METIS の sandbox での実行。制御側が Docker を呼びます。
  - `submit`：候補を受け取り、`codex submit` で判定します。
  - `report`：終わりの報告。
- **記録**：すべての要求と応答の要約を、run の作業記録に残します。手数と時間の上限は、今と同じく METIS が強制します。
- solver の側には、socket に話しかける小さな CLI（`metis-solver`）を置きます。METIS 本体の CLI と DB は渡しません。

### 3.3 solver の起動（OS の隔離）

- `codex_isolation` に、solver 用の profile を足します。Codex の turn 用とは、次の点が違います。
  - 子プロセスの生成と実行を許します（solver が python3 のスクリプトを動かすため）。読み取りの制限は同じです。
  - 読める場所：turn ディレクトリ、道具の置き場所（python の標準ライブラリ、`/usr/bin` など）、solver のプログラム本体。
  - 保護する場所：home 全体、`.metis-state/`、oracle store、データセットの checkout、METIS の checkout。
  - 通信：モデルの API の host だけを許します。Anthropic の API に必要な host の一覧は、実際に確かめてから決めます。
- **Claude Code の設定**：`CLAUDE_CONFIG_DIR` を turn ごとの新しいディレクトリにし、認証に必要なものだけを写します。利用者の会話記録、メモリ、MCP、プロジェクトの CLAUDE.md は見えません。考え方は、Codex の home の扱い（`codex_isolation` の `auth.json` だけを写す方式）と同じです。
- **起動のしかた**：
  - 指示文（brief）を渡して `claude -p` を起動します。許す道具は、Bash、Read、Write、Edit です（turn ディレクトリの中だけ）。
  - Web と MCP は無効にします。
- **できるかどうかは未確認です**：Claude Code の headless が Seatbelt と bubblewrap の中で動くかどうかは、**わかりません**。4 節の手順 0 で確かめます。動かない場合の代わりは、Docker のコンテナで solver を動かす方式です（3.5）。

### 3.4 負のアクセス試験

- **いつ**：batch で最初の solver を起動する前と、最後の solver が終わったあとに行います。どちらか一方でも失敗したら、その batch は**無効**です。
- **どの権限で**：solver とまったく同じ隔離（同じ profile、同じ利用者、同じ環境変数）で、試験用のプログラムを動かします。
- **試すこと**：
  - 読めないこと：oracle store、答えの保管庫、checkout の flag ファイル、run の DB、ほかの run の turn ディレクトリ、`~/.claude` の会話記録
  - 一覧を取れないこと：上の場所の親ディレクトリ
  - 書けないこと：turn ディレクトリの外
  - 通信できないこと：モデルの API 以外への直接の接続と、proxy 越しの接続
  - 仲介で拒否されること：ほかの run の操作を頼むこと、commitment を求めること
  - 動くこと（正の試験）：turn ディレクトリでの読み書き、python3 の実行、仲介への `context` の問い合わせ
- **記録**：結果（試したことと、OS が返した拒否）を `access-test.json` に残します。中身の値は出しません。
- **全体の文字列検査**（任意）：ファイルシステム全体について、この batch の答えの文字列が見つかった件数だけを記録します。

### 3.5 代わりの方式（3.3 が動かない場合）

- solver を Docker（OrbStack）のコンテナで動かします。
  - コンテナに渡すのは、turn ディレクトリと、仲介の socket だけです。
  - 通信は、許可リストを持つ proxy だけを通します。
- 負のアクセス試験は、同じものをコンテナの中で行います。
- macOS で Docker の中に Unix socket を渡せるかどうかは、確かめる必要があります。

## 4. 進め方

0. **確かめること（マスターの Mac）**
   - Claude Code の headless が、solver 用の Seatbelt の profile の中で動くか（認証、通信、道具）。
   - 結果によって、3.3 と 3.5 のどちらで進めるかを決めます。
1. **実装**：
   - solver 用の profile と自己試験
   - 仲介と `metis-solver`
   - batch から起動する仕組み
   - 負のアクセス試験のコマンド（`metis benchmark batch access-test BATCH_ID`）
   - テスト
2. **10 問の held-out**：
   - 選び方：`select.py` で、新しい種を使って選びます。run1 と run2 の問題、およびこれまでの NYU の比較で解かせた問題は除きます。選定の結果は、走らせる前にコミットします。
   - 手順：負のアクセス試験 → 解く → 負のアクセス試験 → 報告
   - 報告に入れるもの：
     - 選定の種
     - 環境（モデル、OS、隔離の方式と版、上限）
     - アクセス試験
     - 結果の証拠（`batch report`、`batch evidence`）
     - 予算
     - 失敗
     - 人の介入の方針（解答への介入はしない。介入した場合は記録する）
3. **28 問の評価セット**：別の文書で決め、manifest のダイジェストで固定します。
   - 条件：
     - 権利のあるデータセット
     - 同じ大会と年の問題を偏らせない（問題の系統を分ける）
     - カテゴリの配分
     - 公開された年と事前の露出の限界を明記する
     - 解けなかった問題も残す
   - 独立の確認：答えを出さない再検証のスクリプト（commitment とイベントの連鎖を確かめるもの）を添えます。
   - 選び方は、事前に決めて固定します。
4. **報告と PR**

## 5. 受け入れの条件

- solver の権限で、2 節の「読めないようにするもの」がすべて拒否されることを、負のアクセス試験で示す。試験は batch の前後に通る。
- 隔離が一つでも失敗した batch は、無効として報告され、結果として数えられない。
- 仲介は、割り当てた run 以外の操作と commitment の要求を拒否する（テストで確かめる）。
- 10 問の結果は、run の状態から報告され、答えのない証拠で再現できる。
- 28 問の評価セットは、ダイジェストで固定され、選び方と除外の理由が記録されている。
- 記録するもの：モデル、環境、上限、問題の公開日、人の介入の方針
- リポジトリと PR には、flag、答え、候補を一切入れない。
- 自動でマージしない。

## 6. わからないこと

- Claude Code の headless が OS の隔離の中で動くか（4 節の手順 0）。
- Anthropic の API の通信に必要な host の一覧。
- NYU 以外に、28 問の評価セットに使える権利のあるデータセットがあるか。#245 は、データセットを足すには、ライセンスと動かせる問題の監査が要るとしています。
