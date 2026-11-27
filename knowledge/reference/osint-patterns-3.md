# OSINT 解法の型（第 3 集）

対象: 2026-11-29 防衛省 U-25 学生大会の OSINT 2 問。既存カード（existing-titles.txt の 273〜313 番台）と重ならない型だけを書いた。

前提と注意:
- 「出典」は代表的な writeup。CTF の writeup が見つからなかった型は「writeup なし（一次情報源のみ）」と明記し、出題予想として扱う。
- 人物を扱う型は CTF の架空人物に限る。実在の私人を特定する手順は書いていない。
- DIVER OSINT CTF では、回答回数の制限（3〜5 回）、地図にピンを置く回答、狭い許容誤差、「対象に連絡しない」「外部サイトを自動収集しない」といったルールがある。防衛省の大会でも同じ種類の制約を想定し、提出前に根拠を 2 つそろえる。

---

## A. 軍事・安全保障

### [OSINT] 統合幕僚監部の報道発表で、外国の艦艇・航空機の確認日時・海域・艦番号を引く
- 見分け方: 写真に中国やロシアの軍艦・軍用機が写っていて、「いつ」「どの海峡を通ったか」「艦番号」「確認した自衛隊の部隊・機種」を問う。説明文に「海上自衛隊が確認」「警戒監視」の言葉がある。
- 最初の一手: 艦首の艦番号（3 桁の数字など）と艦級を読む。次に `site:mod.go.jp/js 艦番号 "XXX"` で検索するか、統幕の報道発表一覧を日付で追う。発表は PDF で、写真、艦級、艦番号、確認した位置（「○○島の西約 200km」など）、通過した海峡、監視した部隊（P-1、P-3C、護衛艦の名前）が載る。
- 情報源: 統合幕僚監部 https://www.mod.go.jp/js/ （報道発表は https://www.mod.go.jp/js/pdf/年/pYYYYMMDD_NN.pdf の形。例: https://www.mod.go.jp/js/pdf/2026/p20260727_02.pdf ）、緊急発進（スクランブル）の四半期の公表も同じサイトにある。
- 確定のさせ方: 報道発表の写真と問題の写真を、艦番号・艦影・レーダーの形で照合する。同じ艦が何度も通過することがあり、発表には「○月○日に通過したものと同一」と書かれることがあるので、問題の日付と合う回を選ぶ。
- 回答形式の注意: 発表の日付（公表日）と確認日（事案の日）は違う。時刻は日本時間。位置は「島からの方位と距離」で書かれるので、座標を問われたら起点の島から計算する（概略値なので許容誤差を確かめる）。
- 出典: writeup なし（一次情報源のみ）。発表の書式は上の PDF で確認した。

### [OSINT] 艦番号・艦種記号から艦名と艦級を確定する（海自・米海軍・中国海軍・ロシア海軍）
- 見分け方: 艦首や艦橋の側面に大きな数字、艦尾に艦名がある。問いが「艦名」「艦級」「所属」「就役日」など。
- 最初の一手: 数字と国を組み合わせて一覧を引く。海自は艦種記号（DDH、DDG、DD、FFM、SS、LST、AOE、MSO など）と番号の組で一意。米海軍は船体分類記号と番号（DDG-xx、CVN-xx、LHD-x）で一意。中国海軍は番号の百の位がおよそ艦種を表す（駆逐艦・フリゲート・補助艦で帯が違う）。ロシア海軍の舷側番号（ボルト番号）は塗り替えが多いので、番号だけで決めず撮影時期と合わせる。
- 情報源: 海上自衛隊の装備（艦艇）ページ https://www.mod.go.jp/msdf/ 、米海軍の艦艇登録簿 NVR https://www.nvr.navy.mil/ 、Wikipedia の艦級ごとの一覧、統幕の報道発表（上のカード）。
- 確定のさせ方: 番号に加えて、艦級ごとの特徴（ヘリ甲板、VLS の位置、マストの形）を写真と照らす。Chris Osieck の記事のように、独立した 2 つの資料（一覧と別の写真）で同じ番号を確かめる。
- 回答形式の注意: 艦名の表記（ひらがなの海自艦名、英語の "USS" の有無、中国艦の拼音か漢字か）は問題文に合わせる。舷側番号は退役・転籍後に別の艦へ再使用されることがある。
- 出典: Identifying and verifying Chinese PLA Navy with OSINT https://medium.com/@chrisosieck/identifying-and-verifyingchinese-pla-navy-with-osint-d062403630be （演習記事・2023 頃）、DIVER OSINT CTF 2025 military/object（ロシアの大型艦のプロジェクト番号を問う） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

### [OSINT] 軍用機のシリアル（機体番号）の読み方と、事故・事件からの逆引き
- 見分け方: 尾翼に「12-0065」「AF 12 065」のような年度入りの番号、または自衛隊機の「xx-xxxx」の番号がある。問いが「機体番号」「コールサイン」「所属部隊」。
- 最初の一手: 米軍機は「会計年度の下 2 桁-連番」の形（尾翼には略して書かれる）。米海軍・海兵隊は 6 桁の BuNo。自衛隊機は先頭の数字が調達年度の末尾、ハイフンの後の先頭の数字が機種の区分（空自の戦闘機は 8 など）を表す。規則は一覧記事で必ず確かめる。事故機なら「機種 + 地名 + 墜落」で検索し、事故の記録サイトでシリアルとコールサインを取る。
- 情報源: Aviation Safety Network の wikibase https://aviation-safety.net/wikibase/ 、Joe Baugher の米軍シリアル一覧 http://www.joebaugher.com/ 、Wikipedia「自衛隊機の機体番号」や各機種の記事、Stars and Stripes などの軍事報道。
- 確定のさせ方: 事故記録と報道で、日付・場所・機種・部隊が一致すること。ICAO の 24 ビットアドレスは米軍が AE〜AF で始まる帯なので、ADS-B の記録と突き合わせられる。
- 回答形式の注意: 「シリアル（機体番号）」と「製造番号（MSN）」「登録記号」は別物。DIVER 2024 では登録記号を製造番号と取り違える落とし穴があった。区切りのハイフンの有無も問題文の例に合わせる。
- 出典: DIVER OSINT CTF 2024 military/osprey1 https://zenn.dev/heuristics/articles/6f9a53aa885c73 、同 introduction/serial（登録記号と製造番号の違い） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata

### [OSINT] 軍の輸送機・要人機のコールサインから任務と積み荷を推定する
- 見分け方: 「RCH」「SAM」「PAT」などで始まるコールサインが示され、「この飛行の目的」「何を運んだか」を問う。記述式や 1 回だけの回答のこともある。
- 最初の一手: 接頭辞の意味を確かめる（RCH は米空軍の航空機動軍団の輸送、SAM は要人輸送の特別任務など）。次に日付・出発地・到着地を ADS-B の履歴で確かめ、同じ時期の外交日程・演習・災害派遣のニュースと重ねる。
- 情報源: ADS-B Exchange https://globe.adsbexchange.com/ 、航空ファンの SNS 投稿、各国の報道（到着地での車列や装備の目撃記事）。
- 確定のさせ方: 機体の登録番号が到着地の写真・記事と一致し、独立した報道が 2 つ以上あること。
- 回答形式の注意: 「公式の名称で」と指定されることがある（積み荷の正式名など）。1 回勝負なら、報道で使われた語をそのまま使う。
- 出典: DIVER OSINT CTF 2026 disinfo/rch https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] ADS-B の履歴を再生して、時刻と位置から機体を特定する（軍用機・ヘリを含む）
- 見分け方: 動画や写真に写る航空機について、撮影日時と大まかな場所が分かっていて、「その機体の登録記号・コールサイン・高度・通過時刻」を問う。機内から別の機体を撮った「air2air」型もある。
- 最初の一手: ADS-B Exchange の replay で日時と範囲を指定し、候補を拾う。時刻は UTC なので日本時間から 9 時間引く。軍用機は「Military」のフィルタで絞る。Flightradar24 は無料の範囲だと古い履歴が見られないことがある。
- 情報源: ADS-B Exchange https://globe.adsbexchange.com/ （replay と trace）、adsb.lol https://adsb.lol/ 、Flightradar24 https://www.flightradar24.com/ 、登録記号の検索は flyteam.jp https://flyteam.jp/ や planespotters.net。
- 確定のさせ方: 映像の中の着陸順・旋回の向き・太陽の位置と、航跡が一致すること。座席番号と翼の位置から機種を、機材数から候補を絞る手もある。
- 回答形式の注意: 気圧高度と GPS 高度は違う。秒単位の時刻を問われたら、航跡の点を細かく見る（再試行が要ることがある）。軍用機は ADS-B を切っていることが多いので、出ないこと自体は否定の根拠にならない。
- 出典: DIVER OSINT CTF 2024 transportation/italy https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata 、DIVER OSINT CTF 2025 transportation/air2air https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata 、Sector035 OSINT CTF 2019（ICAO アドレスから軍のヘリ） https://warnerchad.medium.com/sector035-osint-ctf-2019-writeup-a8b766c9cbf

### [OSINT] 人工衛星の TLE から、指定時刻の位置と直下の施設を計算する
- 見分け方: 「○年○月○日○時に、衛星 X はどこの上空にいたか」「最も近い飛行場は」「高度は何 km か」と問う。偵察衛星や打ち上げ直後の衛星が題材になる。
- 最初の一手: 衛星の NORAD 番号を調べ、指定時刻に近い元期の TLE を取る。Python の Skyfield で `EarthSatellite(line1, line2)` を作り、`sat.at(t)` から `wgs84.subpoint` で緯度・経度・高度を出す。
- 情報源: CelesTrak https://celestrak.org/ 、N2YO https://www.n2yo.com/ 、Space-Track https://www.space-track.org/ （要登録、過去の TLE が取れる）、Skyfield の解説 https://rhodesmill.org/skyfield/earth-satellites.html
- 確定のさせ方: TLE の元期が指定時刻から離れると誤差が大きくなる。元期の近い TLE を 2 つ使って結果がほぼ同じか確かめる。直下点の近くの飛行場は地図で探し、軍の飛行場かどうかを別資料で確かめる。
- 回答形式の注意: 時刻の UTC と現地時刻、高度の単位（km）と小数の桁を確かめる。
- 出典: DIVER OSINT CTF 2024 military/satellite https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata 、Hack-A-Sat 2020 予選の Skyfield の使い方 https://c4ebt.github.io/blog/HackASat2020Quals-Writeups

### [OSINT] 座標で示された軍事施設・大型構造物を、現地語の資料と Wikimapia で特定する
- 見分け方: 座標だけが与えられ、「この構造物の名前」「プロジェクト番号」「建設中の施設の名前（現地の文字で）」を問う。Google マップでは何も表示されない。
- 最初の一手: 緯度・経度の順を両方試す。衛星画像で形を見て（滑走路、乾ドック、レドーム、サイロ）種類を決める。近くの基地名を Wikipedia で引き、現地語（ロシア語、中国語）で検索する。Wikimapia には利用者が書いた施設の説明が多い。
- 情報源: Wikimapia https://wikimapia.org/ 、Sentinel Hub EO Browser https://apps.sentinel-hub.com/eo-browser/ 、Baidu 地図 https://map.baidu.com/ 、高徳地図 https://www.amap.com/ 、Yandex 地図 https://yandex.com/maps/
- 確定のさせ方: 形・大きさ・建設時期が、現地語の記事や百科事典の記述と一致すること。
- 回答形式の注意: 「現地の文字で」と指定されたら簡体字・キリル文字で答える。地図の表示名に付く「建設中」などの語は外す。
- 出典: DIVER OSINT CTF 2025 military/object https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata 、DIVER OSINT CTF 2024 geo/construction https://zenn.dev/heuristics/articles/6f9a53aa885c73

### [OSINT] 軍の施設を運用する部隊・組織を、シンクタンクの報告書と登記で辿る
- 見分け方: レーダーサイトや基地について、「運用している部隊の番号」「その組織の登録番号（ロシアの OGRN など）」を問う。前の問題の答えが次の問題の手がかりになる連問が多い。
- 最初の一手: 施設名で、シンクタンクの PDF 報告書（衛星画像付きの分析）を検索する。報告書が引用している軍事ブログや部隊の住所から、部隊番号を取る。ロシアなら部隊番号（в/ч）で企業登記サイトを引く。
- 情報源: 各国の安全保障シンクタンクの報告書、rusprofile.ru https://www.rusprofile.ru/ （ロシアの法人登記）、Yandex の検索。
- 確定のさせ方: 部隊の住所と施設の位置が合うこと。ブログ由来の情報は未確認として扱い、別の資料で裏を取る。
- 回答形式の注意: 部隊番号と下部組織の番号の両方を求められることがある。問題文の並べ方に従う。
- 出典: DIVER OSINT CTF 2025 military/radar・worker https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

### [OSINT] 防衛省・自衛隊の公開資料（防衛白書、各自衛隊の装備ページ、広報写真）で装備を識別する
- 見分け方: 自衛隊の車両・航空機・艦艇・ミサイルの写真で、「装備の名称」「配備されている部隊・駐屯地」「導入年度」を問う。運営が統合幕僚監部向けの研修を受注していることから、防衛省の大会で出やすい題材と考える。
- 最初の一手: Google レンズで機種の候補を出し、防衛省の装備ページの写真と外形（砲塔、アンテナ、車輪の数、垂直尾翼の数）を比べる。配備先は防衛白書の資料編や各部隊・駐屯地のサイトで引く。
- 情報源: 防衛白書 https://www.mod.go.jp/j/press/wp/index.html 、陸・海・空自衛隊のサイトの装備ページ（https://www.mod.go.jp/gsdf/ 、https://www.mod.go.jp/msdf/ 、https://www.mod.go.jp/asdf/ ）、防衛装備庁 https://www.mod.go.jp/atla/
- 確定のさせ方: 写真の撮影場所（駐屯地祭、観艦式、航空祭）が分かれば、そこに配備されている型と一致するか確かめる。改良型は外形の小さな違いで区別する（「改」「A」などの型の違い）。
- 回答形式の注意: 正式名称（「○○式○○」）と通称が違う。年号（令和・平成）と西暦、年度と年を取り違えない。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] 公的 PDF に埋め込まれた元の画像を抜き出し、撮影時刻やメタデータを読む
- 見分け方: 防衛省や外務省の PDF 資料に載っている写真について、「撮影日時」「作成者」を問う。PDF を画面で見ても日時は書かれていない。
- 最初の一手: PDF を保存して、`pdfimages -all` や Python の PyMuPDF で画像を元の形式のまま抜き出し、exiftool で読む。PDF 自体の作成者・作成日時も `exiftool file.pdf` で読む。Google 検索の期間指定と `filetype:pdf` で資料そのものを探す。
- 情報源: 防衛省 https://www.mod.go.jp/ 、外務省 https://www.mofa.go.jp/ などの PDF。
- 確定のさせ方: 画像のサムネイルと問題の写真が同じこと、メタデータの日時が資料の公表日より前であること。
- 回答形式の注意: EXIF の時刻にはタイムゾーンが書かれていないことが多い。問題文が時差の換算を求めているか確かめる。
- 出典: DIVER OSINT CTF 2024 misc/timestamp（防衛省の PDF の画像） https://zenn.dev/heuristics/articles/6f9a53aa885c73 、DIVER OSINT CTF 2025 introduction/document（米海軍の PDF の作成者） https://hack.nikkei.com/blog/ctf_osint_diver_2025/

## B. 航空・海事の公的情報

### [OSINT] NOTAM と一時飛行制限（TFR）で、訓練・行事・発射の空域と時間を引く
- 見分け方: 「この日に飛行制限があった区域」「NOTAM の番号」「制限の上限高度」を問う。ミサイル発射・演習・要人の訪問・航空祭が題材になる。
- 最初の一手: 日本の飛行場の NOTAM は ICAO の地点記号（RJ・RO で始まる）で引く。米国の NOTAM 検索は外国の地点も引ける。過去の NOTAM は検索サービスに残らないことが多いので、報道や航空ファンの投稿に写った NOTAM の本文を探す。
- 情報源: FAA の NOTAM 検索 https://notams.aim.faa.gov/notamSearch/ 、FAA の TFR 一覧 https://tfr.faa.gov/ 、国交省の航空情報の SWIM 関連ページ https://www.mlit.go.jp/koku/koku_fr15_000037.html （旧 AIS JAPAN は 2025 年 2 月から段階的に閉じ、AIP 閲覧やデジタル NOTAM のサービスに移った。利用に登録が要ることがある）。
- 確定のさせ方: NOTAM の Q 行の座標・半径・高度と、問題の場所が合うこと。期間（B 行と C 行）は UTC の「YYMMDDhhmm」。
- 回答形式の注意: 高度は FL（100 フィート単位）とフィートが混在する。番号は「A1234/26」の形で、年の下 2 桁が付く。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] AIP（航空路誌）の飛行場の章で、駐機場・滑走路の標高や制限空域を答える
- 見分け方: 「その飛行機が駐機していた場所の標高（フィート）」「滑走路端の標高」「制限空域の名前と範囲」を問う。飛行場全体の標高では不正解になる。
- 最初の一手: 機体の写真の記録（JetPhotos など）で、撮影された空港と駐機場を決める。その国の AIP の AD 2 章（飛行場ごとの資料）の駐機場図・飛行場図に書かれた測量の値を読む。日本の制限空域・訓練空域は AIP の ENR 5 章。
- 情報源: 各国の AIP（欧州は各国の航空当局のサイト、日本は上のカードの SWIM 系サービス）、SkyVector https://skyvector.com/ 、OurAirports https://ourairports.com/
- 確定のさせ方: 公式の測量値を使う。地図サービスの標高や推定値は不正解になった例がある。
- 回答形式の注意: 単位（フィートかメートルか）と整数への丸め方。
- 出典: DIVER OSINT CTF 2024 military/osprey3（ポーランドの AIP の駐機場の標高） https://zenn.dev/heuristics/articles/6f9a53aa885c73

### [OSINT] 飛行場の ICAO コードは、印刷された記号ではなく航跡と所在地で決める
- 見分け方: ヘリや小型機の出発地・到着地の ICAO コード（4 文字）を問う。写真や機体に空港の記号が書かれていて、それに飛びつかせる罠がある。
- 最初の一手: ADS-B の航跡で離陸地点を地図に落とし、そこにある飛行場・ヘリポートの名前を調べ、ICAO コードの一覧で引く。日本は RJ・RO で始まり、自衛隊・米軍の飛行場にもコードがある（例: 横田、厚木、嘉手納）。
- 情報源: Wikipedia「日本の空港の ICAO コード一覧」相当の一覧、OurAirports https://ourairports.com/ 、ADS-B Exchange https://globe.adsbexchange.com/
- 確定のさせ方: 航跡の始点が飛行場の滑走路・ヘリパッドに重なること。
- 回答形式の注意: IATA（3 文字）と ICAO（4 文字）を取り違えない。場外離着陸場にはコードがないので、問題文が何を想定しているか確かめる。
- 出典: DIVER OSINT CTF 2025 introduction/flight_from https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

### [OSINT] 航空管制の交信音声から空港を当てる
- 見分け方: ATC の録音が配られ、「どこの空港か（ICAO コード）」を問う。回答回数が少ない。
- 最初の一手: 音声を文字に起こし、周波数・滑走路番号・誘導路名・フィックス名・コールサインを拾う。周波数と滑走路の組で空港を検索し、空港図（AIP の AD 2）で誘導路名を照合する。
- 情報源: LiveATC https://www.liveatc.net/ （周波数の一覧）、各国の AIP、SkyVector https://skyvector.com/
- 確定のさせ方: 周波数・滑走路・誘導路の 3 つが同じ空港で一致すること。自動の文字起こしは数字を誤るので、聞き直す。
- 回答形式の注意: 滑走路の番号は磁方位なので、年月で番号が変わった空港がある。録音の時期に合わせる。
- 出典: DIVER OSINT CTF 2025 transportation/listen https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

### [OSINT] 海上保安庁の航行警報・水路通報で、射撃訓練・演習・発射の海域と期間を引く
- 見分け方: 「この日に射撃訓練が予定されていた海域」「警報の番号」「区域の中心と半径」を問う。自衛隊・米軍の演習、北朝鮮のミサイル、ロケットの打ち上げが題材になる。
- 最初の一手: 全国向けは NAVAREA XI 航行警報（日本が調整国）と日本航行警報、地域ごとは管区の水路通報（PDF）。水路通報には射撃訓練の期間、区域（「北緯・東経を中心とする半径○海里の円内」）、掲げる信号旗が載る。
- 情報源: NAVAREA XI 航行警報 https://www1.kaiho.mlit.go.jp/TUHO/keiho/navarea11.html 、管区の水路通報 PDF（例: https://www1.kaiho.mlit.go.jp/KAN5/tuho/2025/PDF/GO_2025_16.pdf ）、米国 NGA の航行警報 https://msi.nga.mil/NavWarnings
- 確定のさせ方: 警報の座標を地図に描き、問題の場所が中に入るか確かめる。取り消しの警報（CANCEL）が出ていないか見る。
- 回答形式の注意: 座標は度・分（「31-01N 130-19E」）で書かれる。十進の度に直すときに分を 60 で割る。海里と km を取り違えない。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] 海しる（MSIL）で、海域の境界・航路・施設・訓練区域を重ねて見る
- 見分け方: 「この海域は何という区域か」「最寄りの灯台・港の名前」「領海・接続水域・排他的経済水域のどこか」を問う。
- 最初の一手: 海しるで座標を開き、海洋の境界、港湾、航路標識、自衛隊の訓練区域、海底地形などの層を重ねる。
- 情報源: 海洋状況表示システム 海しる https://www.msil.go.jp/
- 確定のさせ方: 層の属性（名称、番号）を開いて読む。海図の情報と矛盾しないこと。
- 回答形式の注意: 層の名称は正式名で答える。境界は表示用の目安なので、ぎりぎりの位置なら問題文の意図を確かめる。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] 船の呼出符号・MMSI・IMO 番号の規則で国と船を絞り、検査桁で読み違いを直す
- 見分け方: 船体に「7JVV」のような英数字、または 7 桁の数字がある。「所有者や船籍が変わっても変わらない番号」を問う。
- 最初の一手: 呼出符号の先頭で国を決める（日本は JA〜JS、7J〜7N、8J〜8N）。MMSI は 9 桁で、先頭 3 桁が国（日本は 431、432）。IMO 番号は 7 桁で、上 6 桁に 7, 6, 5, 4, 3, 2 を掛けた和の 1 の位が最後の桁になる。読み取りがあいまいな桁はこの検査で絞る。
- 情報源: MarineTraffic https://www.marinetraffic.com/ 、VesselFinder https://www.vesselfinder.com/ 、IMO GISIS https://gisis.imo.org/ （要登録）、Wikipedia の船の記事（IMO 番号が併記される）。
- 確定のさせ方: 船名・船型・写真が同じ記録で一致すること。
- 回答形式の注意: 船名は改名されることがある。問題の時点での名前を答える。
- 出典: DIVER OSINT CTF 2025 introduction/ship https://zenn.dev/z4ck_key/articles/diver-osint-ctf-2025-writeup 、同 https://hack.nikkei.com/blog/ctf_osint_diver_2025/

### [OSINT] コンテナ番号（ISO 6346）から運んだ船と時期をたどる
- 見分け方: 写真に海上コンテナの「ABCU 123456 7」の番号がある。「最後に積まれた船の IMO 番号」「写真の撮影日」を問う。
- 最初の一手: 先頭 3 文字の所有者コードで船会社を決め、その会社の追跡ページに番号を入れる。最後の 1 桁は検査桁なので、読み違いの確認に使う。
- 情報源: BIC コードの検索 https://www.bic-code.org/ 、各船会社の追跡（例: MSC https://www.msc.com/en/track-a-shipment ）、集約サイト（SeaRates など）。
- 確定のさせ方: 追跡の記録の港・日付が、写真の場所と季節に合うこと。2 本のコンテナが写っていれば両方の記録が重なる日を取る。
- 回答形式の注意: 追跡の記録は一定期間で消える。船名から IMO 番号へは船の検索サイトで引く。
- 出典: DIVER OSINT CTF 2026 introduction/container https://yocchin.hatenablog.com/entry/2026/07/27/074525 、DIVER OSINT CTF 2024 transportation/container https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata

## C. 日本の公的な情報源

### [OSINT] 国土地理院の空中写真・旧版地図・今昔マップで、過去の姿と年代を確かめる
- 見分け方: 「この建物が建つ前は何だったか」「この道ができたのは何年ごろか」「この島の最高点の標高」を問う。南極の地名や離島が出ることもある。
- 最初の一手: 地理院地図で場所を開き、「年代別の写真」（1945 年以降の空中写真）や標高を見る。撮影年の詳しい情報は地図・空中写真閲覧サービスで写真ごとに引ける。明治以降の旧版地図は今昔マップで並べて比べられる。南極は地理院の南極の地図がある。
- 情報源: 地理院地図 https://maps.gsi.go.jp/ 、地図・空中写真閲覧サービス https://mapps.gsi.go.jp/ 、今昔マップ on the web https://ktgis.net/kjmapw/
- 確定のさせ方: 2 つの年代の写真の間で変化が起きたことを確かめ、その間の年を答える。標高は地形図の標高点・三角点の値を使う。
- 回答形式の注意: 空中写真の「年代」は撮影期間の幅で表示されることがある。標高の丸め方（整数のメートル）を問題文に合わせる。
- 出典: DIVER OSINT CTF 2024 geo/island（南極の島の標高を地理院の地図で） https://zenn.dev/heuristics/articles/6f9a53aa885c73

### [OSINT] 衛星画像の時系列で、建物の完成時期や構造物の変化を月単位で絞る
- 見分け方: 「この家が完成したのは何年何月か」「この施設ができたのはいつか」を問う。ストリートビューに空白の期間がある。
- 最初の一手: Google Earth Pro の過去の画像（時計のアイコン）で、変化の前後の撮影日を探す。もっと細かい月が要るなら、5 日ごとに撮られる Sentinel-2 の画像を EO Browser や Copernicus Browser で並べる。Esri Wayback でも過去の版を比べられる。
- 情報源: Google Earth Pro、Sentinel Hub EO Browser https://apps.sentinel-hub.com/eo-browser/ 、Copernicus Browser https://browser.dataspace.copernicus.eu/ 、Esri World Imagery Wayback https://livingatlas.arcgis.com/wayback/
- 確定のさせ方: 「まだない画像」と「もうある画像」の撮影日を両方示し、その間に入る月を選ぶ。Sentinel-2 は 10m の解像度なので、小さい建物は影や色の変化で判断する。
- 回答形式の注意: 年と月の区切り記号（YYYY/MM など）。雲のある日は使えないので、前後の晴れた日を探す。
- 出典: DIVER OSINT CTF 2025 geo/what3slashes https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata 、DIVER OSINT CTF 2025 geo/hole（Sentinel-2 で滑走路の形を照合） 同上

### [OSINT] 気象庁の過去の観測値・天気図・ひまわり画像で日付と時刻を確定する（既存「影・太陽・天気から撮影日時を絞る」への補足）
- 見分け方: 写真や動画が雨か晴れか、路面が濡れているか、雪があるかで日付の候補を絞れる。候補が 2〜3 日に絞れた最後の決め手として使う。
- 最初の一手: 撮影場所に近いアメダス地点の 10 分ごとの降水量・日照・風を、過去の気象データ検索で開く。広い雲の様子はひまわりの過去画像で見る。
- 情報源: 気象庁 過去の気象データ検索 https://www.data.jma.go.jp/stats/etrn/index.php 、日々の天気図 https://www.data.jma.go.jp/fcd/yoho/hibiten/ 、tenki.jp の過去の衛星画像 https://tenki.jp/past/ 、高知大学の気象画像 http://weather.is.kochi-u.ac.jp/
- 確定のさせ方: 降り始め・止んだ時刻が映像の様子と合うこと。航空機の特別塗装の来日日や展示の期間など、別の条件と重ねる。
- 回答形式の注意: 観測の時刻は日本時間。「午前・午後」まで問う問題もある。
- 出典: DIVER OSINT CTF 2024 transportation/container（雨の記録で日付と午前午後を決める） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata 、DIVER OSINT CTF 2026 misc/sunny_saturday・transportation/telelens https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] 官報で、法令・叙勲・公告・入札・会社の公告の日付と号数を引く
- 見分け方: 「この制度が公布された官報の号数」「この会社の解散の公告日」「この装備品の調達の公告」を問う。
- 最初の一手: 最近の号はインターネット版官報で読める。古い号は国立国会図書館デジタルコレクションで本文検索できる。法令は e-Gov 法令検索で公布日と法令番号を取り、その日の官報を開く。
- 情報源: 官報 https://www.kanpo.go.jp/ 、国立国会図書館デジタルコレクション https://dl.ndl.go.jp/ 、e-Gov 法令検索 https://laws.e-gov.go.jp/
- 確定のさせ方: 号数（本紙・号外・特別号外の別）とページ番号が本文と合うこと。
- 回答形式の注意: 「号外」「特別号外」は番号が別に振られる。年号と西暦。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] 特許・実用新案・意匠を J-PlatPat と Google Patents で引く
- 見分け方: 写真の製品・装置・部品について、「出願人」「特許番号」「発明者として名前が載っている会社」を問う。製品に「PAT.」「特許第○号」の刻印がある。
- 最初の一手: 刻印の番号をそのまま J-PlatPat の番号照会に入れる。番号がなければ、装置の機能を言葉にして Google Patents で検索し、図面で絞る。
- 情報源: J-PlatPat https://www.j-platpat.inpit.go.jp/ 、Google Patents https://patents.google.com/
- 確定のさせ方: 図面の形が写真の製品と一致すること。出願番号・公開番号・登録番号の違いを確かめる。
- 回答形式の注意: 番号の種類（特願・特開・特許）と年の表し方（和暦か西暦か）。
- 出典: writeup なし（一次情報源のみ）。

### [OSINT] 法人番号は 13 桁、会社法人等番号は 12 桁（既存「Wikidata ID・法人番号など公的な ID を答える」への補足）
- 見分け方: 「12 桁の番号」と書かれた問題で、法人番号公表サイトの 13 桁の番号が出てくる。
- 最初の一手: 13 桁の法人番号は、先頭の 1 桁の検査用の数字と、登記の 12 桁の会社法人等番号でできている。12 桁を求められたら先頭の 1 桁を除く。運営会社が分からなければ、店や教室のサイトの「会社概要」「特定商取引法に基づく表記」で運営者を確かめる。
- 情報源: 国税庁 法人番号公表サイト https://www.houjin-bangou.nta.go.jp/
- 確定のさせ方: 商号・所在地・変更履歴が、運営者の表記と一致すること。
- 回答形式の注意: 桁数を問題文で必ず確かめる。商号変更の前後で番号は変わらない。
- 出典: DIVER OSINT CTF 2026 company/cooking https://yocchin.hatenablog.com/entry/2026/07/27/074525

### [OSINT] 調達・入札・行政のオープンデータを、CSV で落として条件で絞る
- 見分け方: 「この工事の入札で 3 位だった会社」「ある年の苦情の理由」「首長がカードで払った金額」のように、公的な記録の 1 行を問う。
- 最初の一手: 問題の施設や事業の名前から、国・自治体の調達・入札の公開ページや、オープンデータの一覧を探す。画面の検索で足りなければ、全件の CSV を落として grep や Python で絞る。日本の国の調達は調達ポータル、防衛省・防衛装備庁は入札公告と落札結果を公開している。
- 情報源: 調達ポータル https://www.p-portal.go.jp/ 、防衛装備庁 https://www.mod.go.jp/atla/ 、NYC Open Data https://opendata.cityofnewyork.us/ 、各国の電子入札・透明性ポータル。
- 確定のさせ方: 交差点名・日付・金額など 2 つ以上の条件で 1 行に絞れること。
- 回答形式の注意: 記録に書かれた語をそのまま使う（分類名の英語など）。金額の通貨記号や桁区切り。
- 出典: DIVER OSINT CTF 2024 geo/public_service（NYC 311 の CSV） https://zenn.dev/heuristics/articles/6f9a53aa885c73 、DIVER OSINT CTF 2025 company/bid・expense https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

## D. 地図・位置の道具

### [OSINT] OpenStreetMap の Way ID を答える・Overpass で条件に合う場所を全部出す
- 見分け方: 「この建物の OSM の Way ID」「公園とコンビニとスーパーが 100m 以内にある県内で最も南の公園」のように、OSM の要素そのものや条件検索を求める。
- 最初の一手: 座標を OSM で開き、「地物を検索」で周りの要素を一覧する。建物・敷地・競技場の区画など、似た Way が重なっていることが多い。条件検索は Overpass Turbo で、`nwr` を使って node・way・relation を漏れなく取る。
- 情報源: OpenStreetMap https://www.openstreetmap.org/ 、Overpass Turbo https://overpass-turbo.eu/ 、Bellingcat の OSM 検索 https://www.bellingcat.com/resources/how-tos/2023/05/08/finding-geolocation-leads-with-bellingcats-openstreetmap-search-tool/
- 確定のさせ方: 問題が「全体を覆う区画」と言うなら、建物ではなく敷地の Way を選ぶ。式典が行われた場所なら、トラックではなく運動場の区画、のように用途で選ぶ。
- 回答形式の注意: OSM のデータは日々変わり、出題の時点と結果がずれることがある。番号だけを答える。
- 出典: DIVER OSINT CTF 2024 military/osprey2（横田基地の Way を選ぶ） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata 、DIVER OSINT CTF 2025 geo/convenience https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata

### [OSINT] Google に情報がない国では、現地の地図サービスとパノラマを使う
- 見分け方: 中国・韓国・ロシア・中央アジアの写真や座標で、Google マップに施設名やストリートビューがない。
- 最初の一手: 中国は Baidu 地図と高徳地図、韓国は Naver 地図と Kakao 地図、ロシアや中央アジアは Yandex 地図のパノラマを使う。検索語は現地語に訳して入れる。
- 情報源: Baidu https://map.baidu.com/ 、高徳 https://www.amap.com/ 、Naver https://map.naver.com/ 、Kakao https://map.kakao.com/ 、Yandex https://yandex.com/maps/
- 確定のさせ方: パノラマの景色が写真と一致し、施設名が現地の地図と記事の両方にあること。中国の地図の座標は独自の測地系（GCJ-02 など）でずれているので、回答の座標は WGS84 の地図で取り直す。
- 回答形式の注意: 名前は現地の文字か、ラテン文字かを問題文で確かめる。距離が同じ候補が複数あるときは運営に確認する（両方正解になった例がある）。
- 出典: DIVER OSINT CTF 2026 geo/stargazing（Yandex のパノラマ） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht 、DIVER OSINT CTF 2024 geo/construction（高徳地図） https://zenn.dev/heuristics/articles/6f9a53aa885c73

### [OSINT] ストリートビューの過去の撮影と Mapillary で、今はない看板や撮影時刻を見る
- 見分け方: 写真の看板や広告が今の景色にない。「その時に掲げられていた広告」「写真の撮影時刻（現地時刻）」を問う。
- 最初の一手: Google ストリートビューの時計のアイコンで過去の撮影を選ぶ。利用者が投稿した道路の写真は Mapillary にあり、撮影時刻が秒まで付いていることが多い。SNS のメタデータは偽の手がかりのことがある。
- 情報源: Google ストリートビュー、Mapillary https://www.mapillary.com/
- 確定のさせ方: 同じ写真か、同じ連続撮影の 1 枚であることを確かめる。
- 回答形式の注意: Mapillary の時刻の表示が現地時刻か UTC かを確かめる。
- 出典: DIVER OSINT CTF 2024 geo/championships（2010 年のストリートビュー） https://zenn.dev/heuristics/articles/6f9a53aa885c73 、DIVER OSINT CTF 2024 investigation/mapper（Mapillary） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata

### [OSINT] 公共交通・シェアサイクルのリアルタイム API の過去の記録から、位置や台数を答える
- 見分け方: 「○月○日 18 時に、この車両番号のバスはどこにいたか」「この駐輪場に返却できた台数」を問う。
- 最初の一手: バス・鉄道の GTFS-Realtime の過去の記録を保存しているサイトで、車両番号で絞る。シェアサイクルは GBFS の station_status を、Wayback Machine や archive.today の保存から探す。
- 情報源: gtfsrt.io https://gtfsrt.io/ 、GBFS の仕様 https://github.com/MobilityData/gbfs 、公共交通オープンデータセンター https://developer.odpt.org/
- 確定のさせ方: 指定時刻に最も近い記録を使い、時差（米国東部の夏時間など）を換算する。
- 回答形式の注意: GBFS の「返却できる台数」は空きドック数（num_docks_available）で、自転車の台数ではない。
- 出典: DIVER OSINT CTF 2026 transportation/250 https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht 、DIVER OSINT CTF 2024 misc/howmany https://zenn.dev/kn1cht/articles/diver-osint-ctf-2024-kakitsubata

### [OSINT] WiGLE で SSID・BSSID の位置と機器のベンダーを引く
- 見分け方: 無線 LAN の SSID や MAC アドレス（BSSID）が示され、「場所」「アクセスポイントのメーカー」を問う。
- 最初の一手: WiGLE の詳細検索で SSID（国・範囲で絞る）や BSSID を入れる。BSSID の上位 3 バイト（OUI）でメーカーを引く。
- 情報源: WiGLE https://wigle.net/ （検索には登録が要る、API もある）、OUI の検索サイト。
- 確定のさせ方: 公式の SSID（施設の案内ページ）と、WiGLE の記録の位置が合うこと。似た SSID（先頭に記号が付くなど）が複数あれば、問題の条件に合うものを選ぶ。
- 回答形式の注意: ベンダー名の表記（会社名の略し方）。DIVER 2025 では別解が認められた例がある。
- 出典: DIVER OSINT CTF 2025 introduction/louvre https://zenn.dev/kn1cht/articles/diver-osint-ctf-2025-kakitsubata 、OhSINT（TryHackMe）など https://infosecwriteups.com/ohsint-on-tryhackme-db8465894688

### [OSINT] 逆画像検索が外れたら、反転・切り抜き・言葉の追加・報道写真の保管庫を試す（既存「有名な場所なら逆画像検索で一発」への補足）
- 見分け方: Google レンズに画像をそのまま入れても一致が出ない。絵画、報道写真、動画の 1 コマなど。
- 最初の一手: 左右反転した画像でも検索する（作品が反転して展示されていた例がある）。注目する部分だけを切り抜く、暗い写真の明るさを上げる、国名や行事名などの言葉を足す。報道写真なら通信社や写真の保管庫で撮影者と日付を取る。Bing、Yandex、TinEye も併用する。
- 情報源: Google レンズ、Yandex 画像検索 https://yandex.com/images/ 、TinEye https://tineye.com/
- 確定のさせ方: 撮影者・作者本人の投稿や、通信社の記録の撮影日で確かめる。
- 回答形式の注意: 作品名が反転版では別の題になっていることがある。問われているのがどちらの版か読む。
- 出典: DIVER OSINT CTF 2026 misc/paint https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht 、DIVER OSINT CTF 2025 geo/Afghanistan https://hack.nikkei.com/blog/ctf_osint_diver_2025/

### [OSINT] 高さ・標高を答えるときは、公式の測量値や点群を年ごとに比べる
- 見分け方: 「レドームの最高点の標高（小数 2 桁）」「建物の高さ」のように、細かい数値を問う。報道の数値と地図の数値が合わない。
- 最初の一手: その国の測量機関が公開している LiDAR の点群や標高データを落とし、Python の laspy で対象の範囲の最大値を取る。新しい年のデータに対象が写っていないことがあるので、複数の年を比べる。日本なら地理院の標高や基盤地図情報の数値標高モデルを使う。
- 情報源: エストニア土地局の標高データ（例） https://geoportaal.maaamet.ee/ 、国土地理院 基盤地図情報 https://fgd.gsi.go.jp/ 、地理院地図 https://maps.gsi.go.jp/
- 確定のさせ方: 点群を図にして、最大値の点が本当に対象の上にあることを見る。台座の高さと報道の高さを足す推定は外れた例がある。
- 回答形式の注意: 「絶対標高」か「地面からの高さ」か。小数の桁と丸め方。
- 出典: DIVER OSINT CTF 2026 geo/elevation（軍のレーダーのレドーム） https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] 事故調査報告書の図から、衝突地点や航跡の座標を取る
- 見分け方: 「この航空機（船）がぶつかった地上の構造物の位置」「事故機の Mode S コード」を問う。墜落地点そのものではない場所を求める。
- 最初の一手: 機種・年・地名で運輸安全委員会の報告書を探す。報告書の推定飛行経路図や付図を地図に重ねて、問われた地点を読む。報告書には登録記号や製造番号も書かれている。
- 情報源: 運輸安全委員会 https://jtsb.mlit.go.jp/
- 確定のさせ方: 報告書の図の目印（道路、建物）を衛星画像と合わせて位置を決める。
- 回答形式の注意: 墜落地点と接触地点を取り違えない。Mode S は報告書で 8 進数のことがあり、16 進数に直す。
- 出典: DIVER OSINT CTF 2026 transportation/conflicted https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht 、DIVER OSINT CTF 2025 transportation/36_years_ago https://hack.nikkei.com/blog/ctf_osint_diver_2025/

---

件数: 33 型（A 軍事 10、B 航空・海事 8、C 日本の公的情報源 7、D 地図・位置の道具 8）。
