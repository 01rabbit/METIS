# 防衛省サイバーコンテスト 作問者の公開実績調査（2023-08 / 2024-02 / 2026-02 / 2026-11 U-25）

調査日: 2026-11-27。公開情報のみ。個人情報は調べていない。

## 要点
1. **[事実] 作問者のクレジットは見つからなかった。** 個人名もチーム名もない。PR TIMES の告知（2023・2024・2026-02・U-25）、@IT の記事、決算説明資料、参加者の writeup（st98、waki285、saku0512、tan など）のどれにも記載がない。
2. **[事実]** 名前が出るのは運営を受託した会社だけ。2023 と 2024 はバルク（「バルクグループ受託」）、2026-02 と U-25 は VLCセキュリティアリーナ。告知の発信元は VLCセキュリティ。
3. **[事実]** 名前に近いものは 2 件だけで、どちらも実在の人物ではない。2023 の PWN 問題に付いた「By C 言語ルーキー」（作中のキャラクター）と、2026-02 の画像の EXIF に入っていた `Make: CTF_Creator`。
4. **[事実]** U-25 の問い合わせ先は `@mssinc.jp`（株式会社MSS。マーケティングリサーチと販促の会社）。参加受付などの窓口と見られる。作問との関係を示す材料はない。
5. **[事実]** VLC グループには技術ブログに当たるものがない。コラムはランサムウェア対応の 1 本だけ。公開されている技術の材料は CYBERGYM の研修カタログくらいしかない。
6. **[推測]** 研修カタログ（ペネトレーションテスト、デジタルフォレンジック、SIEM 分析、ランサムウェア/LockBit 対応、OT、AWS、セキュア開発、AI セキュリティ）は、これまでの出題分野とよく重なる。Network カテゴリの「列挙→CMS exploit→pivot」型と、Forensics の「Windows 痕跡」型は、研修のシナリオ演習が元になった可能性がある。
7. **[推測]** 作問者個人の癖は追えない。そのため、傾向分析は過去問の実績（下の表）と、研修から見えるグループの技術領域で行うのが現実的。

---

## 1. クレジットの有無（確認した事実）

| 対象 | 作問クレジット | 備考 |
|---|---|---|
| PR TIMES 2023（000000012.000096155） | なし | 「防衛省サイバーコンテスト2023（バルクグループ受託）」、運営は株式会社バルク |
| PR TIMES / @IT 2024 | なし | 運営をバルクホールディングスが受託 |
| バルクHD 2024年3月期 Q3 決算説明資料（2024-02-14） | なし | 「2023年に引き続き『防衛省サイバーコンテスト2024』の運営業務受託」「ハッカー人材200人計画の推進（今期100人）、CTFの開催」 |
| PR TIMES 2026-02（000000041.000096155） | なし | 業務委託会社は VLCセキュリティアリーナ |
| PR TIMES U-25（000000086.000096155） | なし | 「初級～中級の問題が中心」。予定カテゴリは Web/Pwn/Forensics/Crypto/Network/Programming（正式なものは約 3 週間前に発表）。問い合わせ先は mssinc.jp |
| 2023 writeup（tan.hatenadiary.jp） | なし | PWN 問題に「By C 言語ルーキー」（キャラクター名）。規約に「防衛省及び業務受託会社の指示に従う」 |
| 2024 writeup（st98） | なし | 運営からの挨拶文があるだけ |
| 2026-02 writeup（waki285、saku0512） | なし | EXIF の Make が `CTF_Creator` |
| 入札情報 2023（nsearch.jp） | — | 2023-03-08 入札。落札は株式会社バルク（480 万円）。参加はバルク、デジタルハーツ、リチェルカセキュリティ |
| 防衛省 過去問ページ | 未確認 | HTTP 403 で取得できなかった |
| 2025 大会（参考） | — | VLC 系ではない。writeup では作問は AGEST と書かれている（運営発表は確認していない） |

作問者が公にクレジットされていないので、手順 2（作問者個人の実績調査）はできなかった。推測で人を特定することもしていない。

## 2. VLC グループ組織としての公開発信

### 確認した事実
- グループ構成: VLCセキュリティ、VLCセキュリティコンサルティング、VLCセキュリティアリーナ、VLCセキュリティラボ、サイバージムジャパン（vlcsecurity.com の会社フィルタ）。
- **VLCセキュリティラボ**: 公開の技術ブログは見つからなかった。Wantedly の会社紹介では、検査実績は約 500 社以上。スイスの ImmuniWeb（AI を使う脆弱性診断）と提携している。バルクHD は「AI駆動脆弱性スキャニング」と「ダークウェブインテリジェンス調査」を前面に出している。
- **コラム**（vlcsecurity.com/column/）: 「初動は、当日には作れない ～ランサムハウス事案から考える企業の危機対応～」の 1 本だけ。技術的な詳細は書かれていない。
- **CYBERGYM オープントレーニング**（vlcsecurity.com/open_training/）の講座名:
  - サイバー攻撃対応実践、初めてのインシデント対応、ランサムウェア対応実践、インシデント対応 LockBit 向け
  - Cyber-Threats and Defense Essentials（APT 攻撃の検知ハンズオンあり）
  - ペネトレーションテスト実践（Penetration Tester Training）
  - デジタルフォレンジック実践
  - 攻撃の痕跡を見つける SIEM 分析
  - OT サイバーセキュリティ実践基礎、OT ネットワーク防御（Nozomi Networks 版）、OT 機器防御（TXOne 版）、ICS Defense Essentials
  - 脆弱性を作らないセキュア開発実践（Secure Coding for Developers）
  - AWS クラウドセキュリティ、AI セキュリティ実践、金融向けサイバー攻撃対応、Zero to Hero、ISC2 CC 対策
- **Penetration Tester Training の内容**（topout.co.jp CG-PTT2D、CTC 教育サービス、販売代理店の各ページ）:
  - 学ぶこと: ネットワーク情報収集、Web 情報収集（攻撃点の発見）、Kali Linux、Metasploit、Web アプリの代表的な攻撃
  - 3 日間版には CTF 演習と、「銀行 Web サイトのペネトレーションテスト」を通しで行う総合演習が付く
  - 使うツールは Nmap と Metasploit。演習は分離された仮想環境で行う。イスラエルのレッドチームが開発に関わった
- 決算資料（2024-02）: 金融機関向けの IT・OT トレーニングシステムを置いた CYBERGYM 横浜アリーナ。警視庁、警察庁、陸上自衛隊のサイバー要員の外部委託教育。丸紅、SYSTEX との OT セキュリティ協業。
- デジタルフォレンジック講座の詳しいカリキュラムは公開されていなかった。

### 研修から出題されそうな技術（推測）
| 研修領域 | 過去問での対応（事実） | U-25 で出そうな形（推測） |
|---|---|---|
| ペネトレーションテスト（Nmap/Metasploit/Web） | 2024 Network: ポートスキャン→vhost/dir 列挙→CMS のバージョン特定→CMS exploit→reverse shell→コンテナ pivot、SUID、MariaDB | 列挙から既知 CVE を突く段階式の問題。Kali の標準ツールで解ける |
| デジタルフォレンジック | 2023: FTK Imager、削除ファイル、USB の event log。2024: NTFS ADS、resident MFT、USN journal、メモリから 7z/環境変数。2026-02: SquashFS、削除された SQLite、PDF 内の JS | Windows の痕跡（MFT/USN/EVTX）、メモリ、削除データの carving |
| ランサムウェア/LockBit 対応 | 2026-02「囚われの記録」: ランサムウェアを解析し、ハードコードされた XOR 鍵で復号 | ランサム検体を静的解析して鍵を取り出し、ファイルを復号する |
| SIEM 分析 / APT 検知 | 2023: proxy log、DNS 列挙。2026-02: DNS exfil（Base32）、ICMP covert channel | ログや pcap から C2 や exfil を復元する |
| OT/IoT | 2026-02: CoAP でのポーリング＋モールス、HTCPCP、UART bitstream（2024） | CoAP、MQTT、Modbus などの平文プロトコルを pcap か実機（模擬）で読む |
| セキュア開発 / Web | SQLi(UNION/SQLite)、traversal、SSRF（10 進 IP）、XSS（エンティティ化した javascript:）、JWT（none、HS256 総当たり）、GraphQL introspection、Unicode 正規化 XSS | 典型的な Web 脆弱性と簡単なフィルタ回避の組み合わせ |
| AI セキュリティ | 過去問にはない | 新しい研修なので、プロンプトインジェクション系が初登場する可能性は低いがゼロではない |
| 金融向け | 総合演習が「銀行サイト」 | 架空の銀行や企業の事件を物語にした問題文（2023 の Web にあった人物入りシナリオと同じ型） |

## 3. 年度をまたいで見える作り方の傾向（writeup から確認した事実、主体は組織）
- **物語仕立て**: 2023 は Web で架空の人物（Jonathan、Michael、Jessica）を使った社内事件のシナリオ。2026 は詩的な日本語タイトル（「越境パス」「静寂の調べ」など）。U-25 は映画『楽園追放 心のレゾナンス』とのタイアップ。
- **配点**: 2026-02 は 10/20/30 の 3 段階で、各カテゴリ 4〜6 問。ヒントは減点制で、上から順にしか開けない（2023）。
- **多段エンコード**: EXIF に Base64 と ROT13、Vigenère→Playfair、MD5 から鍵と IV を作って AES-CBC。手がかりはメタデータや散文の中に隠す。
- **既知 CVE の利用**: ShellShock（2023 PWN）、CMS exploit（2024）。
- **難しめの問題でも「独自の簡略化」**: ML-DSA の nonce 再利用（2026-02）、LCG seed の総当たり（2024）、時刻 seed の random（2026-02）。
- **Programming**: 数理系の逆算（Game of Life を Z3 で逆算、ロジスティック写像、LFSR の周期、LU 分解）と、独自のバイナリプロトコルを話すクライアントの実装。
- **Trivia**（2023・2024）: 暗号史（RSA の R、AES の候補名）、最も若い番号の CVE、MFA の要素。U-25 の予定カテゴリには Trivia も Misc もない。
- **品質面**: 2023 には成立が疑わしい問題（Hash Extension）や、問題文の URL の誤りへの指摘がある。問題文の誤りに備えて、運営への確認ルートを確保しておくのが望ましい。

## 出典
- https://prtimes.jp/main/html/rd/p/000000012.000096155.html （2023 告知）
- https://atmarkit.itmedia.co.jp/ait/articles/2401/05/news031.html （2024 告知記事）
- https://www.nse.or.jp/listing/search/files/140120240214537101.pdf （バルクHD 決算説明資料 2024-02-14）
- https://prtimes.jp/main/html/rd/p/000000041.000096155.html （2026-02 告知）
- https://prtimes.jp/main/html/rd/p/000000086.000096155.html （U-25 告知）
- https://nsearch.jp/nyusatsu_ankens/64085e01445ed2038ab2a6ed （2023 入札情報）
- https://tan.hatenadiary.jp/entry/2023/08/07/211835 （2023 writeup）
- https://nanimokangaeteinai.hateblo.jp/entry/2024/02/25/210059 （2024 writeup）
- https://nanimokangaeteinai.hateblo.jp/entry/2025/02/02/210029 （2025 writeup、AGEST への言及）
- https://zenn.dev/waki285/articles/2026-modctf-writeup 、https://zenn.dev/saku0512/articles/e33e6df540df45 （2026-02 writeup）
- https://vlcsecurity.com/ 、/column/ 、/open_training/ 、/training/ （VLC 公式）
- https://www.topout.co.jp/training/CG-PTT2D （CYBERGYM Penetration Tester Training の内容）
- https://www.school.ctc-g.co.jp/course/CG004.html 、https://cyber-processmind.co.jp/cybergym/penetration-tester-training/ （同講座の代理店ページ。検索結果の要約で確認）
- https://sg.wantedly.com/companies/company_5218193/about （VLCセキュリティラボの会社紹介。検索結果の要約で確認）
- 取得できなかったもの: mod.go.jp の過去問ページ（403）、cybergymjapan.com と vlcsecurity.jp（接続拒否）、moneyforward-dev.jp の 2026 writeup（404）
