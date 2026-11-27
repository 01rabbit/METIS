# OSINT 解法パターン集（日本の CTF 中心）

調査日: 2026-11-26。対象は TsukuCTF 2022/2023/2025、DIVER OSINT CTF 2024〜2026、防衛省サイバーコンテスト 2023/2025、picoCTF。各 writeup の要点を自分の言葉でまとめた。flag の値は書いていない。

## 0. 大会ごとの傾向（最初に読む）

- **TsukuCTF**: ほぼ全問が「写真 → 場所 → 座標 / 日付 / 名称」。易しい問題は Google レンズ一発で解けることが多い。点数が高い問題では、レンズで当たりが出ない写真、ナンバープレートや看板の一部だけ、SNS やペーストサイトを辿る問題が出る。2025 では海外（スイス、インドネシア、ウクライナ）の比率が上がり、翻訳と現地語での検索が必要になった。2023 では提出回数の制限はなかったが、2022 は 10 回までだった。
- **DIVER OSINT CTF**（TsukuCTF と同じ作問基盤）: 交通（航空、船舶、バス、鉄道）、地番、OSM の Way ID、ブロックチェーン、LiDAR、太陽の方位など、一次データを引く問題が多い。
- **防衛省サイバーコンテスト**: OSINT というカテゴリはない（PG/NW/WE/CY/FR/PW/TR）。それでも OSINT に近い小問は出る。配布ファイルの中の写真から建物を特定する（2023 は FR 扱いで、建物名をヘボン式ローマ字で答えた）、Office 文書のメタデータから人名を取る、CVE を調べて CVSS を答える、メールの Received ヘッダを読む、robots.txt を見る、などである。flag は常に `flag{...}` の形で、文字種と桁数が問題文で指定される。公式の過去問ページ（mod.go.jp）は WebFetch では 403 になったので、ブラウザで開く。
- **SECCON Beginners**: 2021〜2025 の writeup を探したが OSINT カテゴリは見つからなかった。OSINT に近いのは misc/forensics の EXIF 程度である。
- **picoCTF**: OSINT カテゴリはない。Forensics の「information」「So Meta」「CanYouSee」は、EXIF/XMP の License、Artist、Attribution URL といったフィールドに flag（Base64 のこともある）を入れる型で、カード 1 にまとめた。

## 1. 共通の手順（全問で最初にやる）

1. `exiftool -a -G1 file` で GPS、撮影日時、オフセット、機種、XMP/IPTC のコメントを確認する。PNG は `strings` と IEND の後ろのデータも見る（TsukuCTF23 CtrlAltPrtSc では、切り抜き画像の復元ができないかを確かめた）。
2. 問題文を分解する。「何を答えるか」（撮影地点か、写っている対象物か、施設の住所か、施設の郵便番号か）と、形式（区切り文字、桁数、四捨五入か切り捨てか、JST か）を最初に書き出す。
3. Google レンズは**特徴のある部分を切り抜いて**かける。全体の画像だけで判断しない。レンズで当たらなければ Bing、Yandex、Baidu の画像検索も試す（TsukuCTF23 の udon_2023 では Bing だけが当たった）。鏡像の可能性があれば左右を反転してからかける（DIVER26 paint）。
4. 読める文字はすべて書き起こして、そのまま検索する。店名、電話番号の一部、ドメインの断片、標識などである。
5. 候補を見つけたら、ストリートビューで**撮影方向と周囲の物の並び**が一致するかを確かめてから座標を取る。

---

### [OSINT] EXIF / メタデータに答えが入っている
- 見分け方: 写真が 1 枚だけで、問題文に「いつ撮ったか」「どの機種か」とある。または画像に手掛かりがほとんどない。picoCTF のように、分野が Forensics でも内容は OSINT に近い問題もある。
- 最初の一手: `exiftool -a -G1 -s img`。GPS があれば `-n` を付けて十進数の座標で出す。
- 情報源: exiftool https://exiftool.org/ 。SNS は投稿時に EXIF を消すことが多い。DIVER26 nui では、元のブログから**原本の画像**をダウンロードして EXIF を読んだ。
- 確定のさせ方: GPS の座標を Google マップで開き、写真の景色と合うかを見る。撮影日時は `OffsetTime` を見て、JST に直す必要があるかを確かめる。
- 回答形式の注意: TsukuCTF23 eruption は `YYYY/MM/DD` で JST だった。DIVER26 nui は「日付 + メーカー名と機種名」だった。picoCTF の License フィールドは Base64 なので、デコードしてから答える。
- 出典: https://zenn.dev/takumi1001/articles/f859e26cf1bff5 , https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht , https://pathogenickatt.github.io/writeups/2025-05-30-Information_PicoCTF

### [OSINT] 有名な場所なら逆画像検索で一発
- 見分け方: ランドマーク、城、美術作品、変わった設備（らせん状のエスカレーター、パイプオルガン、香水の瓶が並ぶ展示）が写っている。配点が低い。
- 最初の一手: 対象物だけを切り抜いて Google レンズにかける。問題文にあるキーワード（例:「ポルトガル」）を検索語に足す。
- 情報源: Google レンズ。旅行ブログ、トリップアドバイザー、地元ニュースの記事。
- 確定のさせ方: 複数の写真で同じ構造かを比べる。似た物が同じ場所に複数あることに注意する。防衛省 2023 では、同じ城の中の別の櫓と取り違えかけた。TsukuCTF23 castle では、有名な城ではなくレプリカだった。
- 回答形式の注意: 答えるのは対象そのものの名前か、それを含む施設の名前か、エリアの中心か。TsukuCTF23 castle は公園のエリアの中心を答えた。名前はヘボン式ローマ字、公式サイトのドメイン（スキームと `www.` を付けるかどうかは例に合わせる）などで指定される。
- 出典: https://nanimokangaeteinai.hateblo.jp/entry/2025/05/04/120100 , https://qiita.com/kusano_k/items/4985775b1cfb87478479

### [OSINT] 記念碑・プレート・説明板の日付や名前（現地の文字が読めない）
- 見分け方: 「式典の日付」「寄贈者」「建立者」を問われる。写真では碑の文字が判読できない。
- 最初の一手: 場所を特定したら「場所の名前 + 式典 / 除幕 / 寄贈 / 完成」で検索する。地元のニュースサイト、市の広報、団体の SNS を見る。
- 情報源: 地元ニュースのサイト、自治体の広報 PDF、X や Facebook の投稿。TsukuCTF23 kiZOU では、寄贈者の名前が SNS の投稿に書いてあった。
- 確定のさせ方: 碑に「○年○月吉日」としか刻まれていない場合は、式典の記事で**日にち**を確かめる。日付を総当たりで当てにいかない（TsukuCTF25 Casca では総当たりした writeup があったが、時間の無駄だった）。
- 回答形式の注意: 和暦で書かれていれば西暦に直す。`YYYY/MM/DD` のゼロ埋めに注意する。
- 出典: https://zenn.dev/ryo_a/articles/58496d73d38360 , https://qiita.com/km-qiita/items/3616ee42aefdbdc73ada

### [OSINT] 点字・多言語の説明板
- 見分け方: 説明板に点字や現地語が写っている。
- 最初の一手: 点字の 1 行目を五十音の対応表で読む。1 行目には施設名が書かれていることが多い（TsukuCTF25 power）。外国語は機械翻訳したうえで、**キーワードは 1 語ずつ辞書で確かめる**。ウクライナ語の「гімназія」は学校（ギムナジウム）であって、体育館ではない。
- 情報源: 日本点字の対応表、Google 翻訳、各言語版の Wikipedia。
- 確定のさせ方: 読めた名前の公式サイトや自治体のページで、場所と説明文が合うかを確かめる。
- 回答形式の注意: 座標の場合は桁数と切り捨ての規則に従う。
- 出典: https://zenn.dev/ryo_a/articles/58496d73d38360 , https://github.com/atsushi2965/TsukuCTF_2025-full_weak_bachelor

### [OSINT] 看板・店名・チェーン店の支店を総当たりで絞る
- 見分け方: チェーン店、会社名、ブランドのロゴが一部でも読める。景色に特徴がない。
- 最初の一手: 店名を検索して、公式サイトの**店舗一覧 / 事業所一覧**を手に入れる。支店の数が少なければ、Google マップで全部を順に開いて確かめる（TsukuCTF25 schnee はスイスのスポーツ店で、同じ町に 3 店舗だった。rider はインドネシアのフライドチキン店。TsukuCTF23 river は会社の事業所一覧から探した）。
- 情報源: 公式サイトの店舗検索、Google マップでのチェーン名の検索。看板にあるドメインの断片（`.ch` など）から国を決める。
- 確定のさせ方: ストリートビューで、点字ブロック、街灯、中央分離帯、看板の並びが一致するかを見る。最初から狭い範囲に限って探すと見逃す（rider での教訓）。閉店した店は、Google マップの「閉業」表示や過去のストリートビューで確かめる（DIVER24 chain）。
- 回答形式の注意: 店の入口の座標か撮影地点の座標か、問題文の書き方を確かめる。
- 出典: https://zenn.dev/ryo_a/articles/58496d73d38360 , https://zenn.dev/cyber_tornato/articles/66354575eea6cf

### [OSINT] 電話番号・学校・ドメインの断片を検索演算子で絞る
- 見分け方: 看板に電話番号の一部、`○○.ed.jp` のようなドメインの一部、住所の一部が写っている。
- 最初の一手: `"3636" site:ed.jp` のように、読めた部分と `site:` を組み合わせて検索する（TsukuCTF23 3636 では幼稚園が見つかった）。電話番号の市外局番から地域を絞る。
- 情報源: Google の検索演算子（`site:`, `""`, `intitle:`, 期間指定）。
- 確定のさせ方: 見つけた施設の周りをストリートビューで歩き、**写真と同じ看板**を見つける。答えるのは施設ではなく看板の位置のことがある。
- 回答形式の注意: 問題文の指示どおりに四捨五入する（3636 は小数第 3 位）。
- 出典: https://zenn.dev/ryo_a/articles/898d931d21c7ca , https://hackmd.io/@eaint/tsukuctf-2023-writeup

### [OSINT] ナンバープレート（地名・外交官ナンバー）と道路標識
- 見分け方: 日本のナンバープレートの地名表示（例:「下関」）、国道や県道の番号標識、交差点名の標識、外交官ナンバー（青地の「外」「領」「代」）が写っている。
- 最初の一手: プレートの地名から管轄の運輸支局を調べて、県や市まで絞る。標識の路線番号でその地域の道を特定し、交差点名の標識に書かれた地名を検索する。外交官ナンバーは、番号の並びの中に国を表すコードがあるので、それで国を特定する。左側通行か右側通行かで国を絞る（TsukuCTF25 rider）。
- 情報源: Wikipedia「日本のナンバープレート」の地名一覧 https://ja.wikipedia.org/wiki/日本のナンバープレート 、路線と交差点の一覧サイト、海外の標識は GeoHints https://geohints.com/ 。
- 確定のさせ方: ストリートビューで交差点名の標識を探して一致を確かめる。
- 回答形式の注意: 求められるのは、交差点名か、大使館の代表電話（車の所有者ではない）か。DIVER24 number では大使館の代表電話を答えた。
- 出典: https://zenn.dev/cyber_tornato/articles/66354575eea6cf

### [OSINT] 電柱のプレート番号
- 見分け方: 電柱に番号札が写っている。日本では「線路名（多くは地名）+ 番号」の形である。韓国の電柱は `0224F9811` のような数字と英字の並びで、DIVER26 where ではこれを使った。
- 最初の一手: 韓国の電柱なら ElecMap https://elecmap.kr/ に番号を入れれば座標が出る。日本の電柱には番号から位置を引く公開データベースがない（ここは writeup ではなく一般知識）。線路名の地名や会社略号（東電 / 関電 / NTT）から地域を絞り、その後ストリートビューで同じ札を探す。
- 情報源: ElecMap（韓国）。日本は検索と地名辞典を使う。
- 確定のさせ方: ストリートビューで同じ番号札が写っている電柱を見つける。
- 回答形式の注意: 求められるのは電柱そのものの座標か、その土地の地番か（DIVER26 kaitai1 では、電柱が立っている土地の地番を答えた）。
- 出典: https://yag.xyz/en/osint/where/ , https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] 地番・Plus Code・what3words・MGRS など座標以外の位置の表し方
- 見分け方: 答えが「地番」「Plus Code」「OSM の Way ID」「what3words」で指定されている。問題文に MGRS のグリッドコードがある。
- 最初の一手: 場所を確定してから、それぞれの表し方に変換する。地番は chiban.io https://chiban.io/ や法務局の地図データで調べる。Plus Code は Google マップで地点をクリックすれば出る。Way ID は OSM https://www.openstreetmap.org/ で対象をクリックし、URL の `way/<id>` から取る。MGRS は変換ツールを使うか、Python の `mgrs` で計算する。
- 情報源: chiban.io、登記所備付地図、OSM、Overpass Turbo https://overpass-turbo.eu/ 、what3words。
- 確定のさせ方: 地番図は任意の座標系なので、地図と重ねると**ずれる**。道路の形を基準に自分で合わせ直す（DIVER26 kaitai1）。Overpass で探すときは条件を緩めすぎない。DIVER25 convenience では、最初に出した答えが外れた。
- 回答形式の注意: 地番は半角数字とハイフンで書く。「地番未定」などの付記は表記どおりに写す。Plus Code は 7 文字で `+` を含める（TsukuCTF23 udon_2023）。
- 出典: https://zenn.dev/cyber_tornato/articles/66354575eea6cf , https://zenn.dev/syurenuko/articles/458d95fbef04fa , https://hackmd.io/@eaint/tsukuctf-2023-writeup

### [OSINT] 駅名標・車内表示・時刻表・鉄道
- 見分け方: 駅の表示、路線の色、駅ナンバリングの英字、車内に置かれたフリーペーパー、車窓が写っている。駅の放送の音声が配られている。
- 最初の一手: 路線の色と駅ナンバリング（英字 1〜2 文字 + 数字）で鉄道会社と路線を絞る。フリーペーパーの発行元から鉄道会社がわかる（TsukuCTF22 sky）。車窓の写真は、島や山などの地形と線路から見通せる方向で位置を決める（TsukuCTF23 TrainWindow）。放送の音声は、番線、時刻、行先で時刻表を引く（DIVER25 next_train）。
- 情報源: 鉄道会社の路線図と時刻表、駅のアートを記録しているブログ、ストリートビュー（ホームの中まで入れることがある）。
- 確定のさせ方: 車窓の場合は、写っている建物が線路から見える位置にあるかを確かめる。駅の場合は、駅の周りの店をストリートビューで見る。
- 回答形式の注意: 「駅」を付けない、半角数字、公式の表記どおりに書く。漢字、かな、英語のどれでもよい問題もある。列車番号は時刻表の英字と数字の形式に従う（DIVER24 youtuber）。
- 出典: https://dev.classmethod.jp/articles/tsukuctf2022-writeup/ , https://zenn.dev/syurenuko/articles/458d95fbef04fa , https://zenn.dev/takumi1001/articles/f859e26cf1bff5

### [OSINT] 空港・航空機の機体登録記号（tail number）
- 見分け方: 尾翼や胴体に JA で始まる記号（海外なら N、B など）が写っている。空港、管制塔、滑走路の番号、航空会社の塗装、空港内の作業車両の番号が写っている。
- 最初の一手: 機体登録記号を読み取り、その機体が運航した便の履歴を調べる。機体の型式も引く（DIVER24 serial では製造番号を答えた）。読めないときは、管制塔の形や滑走路の番号、作業車両の番号を検索する（TsukuCTF23 airport）。路線の少ない LCC が写っていれば、その会社の就航地一覧から空港を絞る（TsukuCTF22）。
- 情報源: Flightradar24 https://www.flightradar24.com/data/aircraft/ 、ADS-B Exchange https://globe.adsbexchange.com/ （過去の航跡を再生できる）、planespotters.net、JetPhotos、空港の到着便一覧。
- 確定のさせ方: 機体がよく行く空港を順に試すだけで終わらせない。写真の背景（ターミナル、山）と照らし合わせる。動画の場合は、日没の時刻や到着の順番と一致するかを確かめる（DIVER26 air2air2）。
- 回答形式の注意: IATA の 3 文字か ICAO の 4 文字か。「空港」を付けない。答えが「登録記号_コールサイン」の組み合わせになることもある。
- 出典: https://hackmd.io/@eaint/tsukuctf-2023-writeup , https://zenn.dev/cyber_tornato/articles/66354575eea6cf , https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] 船舶・バスなど、航空機以外の乗り物
- 見分け方: 船体の名前や大学の塗装、バスの車両番号や系統番号、ラッピング車両が写っている。
- 最初の一手: 船は船名か IMO 番号で AIS の履歴を調べる。バスは事業者の発表資料で車両番号を確かめ、GTFS-Realtime の過去データを車両 ID と日時で絞り込む（DIVER26 250）。
- 情報源: MarineTraffic https://www.marinetraffic.com/ 、VesselFinder、各国の運輸安全委員会の事故報告書、Moovit（海外の系統）。
- 確定のさせ方: 船体の特徴（クレーンの位置など）を公式の動画と見比べる。時刻は夏時間を含めたタイムゾーンを換算する。
- 回答形式の注意: 船名と IMO 番号をどちらも書く問題がある。
- 出典: https://zenn.dev/syurenuko/articles/458d95fbef04fa , https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht

### [OSINT] 建物の形・衛星写真・眺めの方向で照合する
- 見分け方: 高層ビル、窓からの眺め、雪の谷、テニスコートとアンテナなど、文字のない景色。
- 最初の一手: 写っている建物を 1 つだけでも特定する（レンズを使うか、地区ごとの高層ビル一覧を見る）。次に撮影者の位置を逆算する。2 つの建物が重なって見える線上に撮影地点がある。特殊な施設は Wikipedia の一覧から候補を作る（TsukuCTF23 grass_court では電波望遠鏡の一覧を使った）。
- 情報源: Google マップの航空写真と 3D 表示、Google Earth（過去の衛星写真）、不動産サイトの物件写真（TsukuCTF25 buildings）。
- 確定のさせ方: ストリートビューで横断歩道や屋上の室外機など細部が一致するか、写真の画角を再現できるかを確かめる。工事の時期は過去の衛星写真で年月まで絞る（DIVER25 what3slashes）。
- 回答形式の注意: 撮影地点か、写っている建物か。眺めの問題は建物の開業日を答えることもある（TsukuCTF22 Where）。
- 出典: https://zenn.dev/ryo_a/articles/58496d73d38360 , https://zenn.dev/takumi1001/articles/f859e26cf1bff5 , https://dev.classmethod.jp/articles/tsukuctf2022-writeup/

### [OSINT] Google マップのクチコミ写真・食べログ・不動産サイト
- 見分け方: 料理、器、店の内装、物件の外観、QR コードなど、店や物件ごとの細部が写っている。
- 最初の一手: 料理や器の様式から地域を絞り、食べログや Instagram で料理名と地名を組み合わせて検索する（TsukuCTF23 koi では、投稿に写ったマッチ箱から店名がわかった）。物件は看板にある不動産会社の電話番号から会社を割り出し、その会社の物件一覧を見る（TsukuCTF23 tsukushi_estate では、物件の詳細ページに竣工年月があった）。
- 情報源: 食べログ https://tabelog.com/ 、Google マップのクチコミ写真（ブラウザで「写真」タブ → 「クチコミ」）、SUUMO や LIFULL HOME'S、会社のサイト。
- 確定のさせ方: 器、調味料、タイルの模様などを、候補の店舗のクチコミ写真と 1 つずつ見比べる。
- 回答形式の注意: 電話番号はハイフンなし、竣工年月は `YYYY_MM`、商品名は公式メニューの表記（空白、「ver.」）どおりに書く。QR コードの問題では、リダイレクトされる前の URL を答えた（TsukuCTF23 flower_bed）。
- 出典: https://hackmd.io/@eaint/tsukuctf-2023-writeup , https://zenn.dev/takumi1001/articles/f859e26cf1bff5 , https://dev.classmethod.jp/articles/tsukuctf2022-writeup/

### [OSINT] SNS 投稿・削除された動画・ハッシュタグの時系列
- 見分け方: ニュース記事、Telegram の投稿、YouTuber の騒動などが出発点になっている。答えが動画の URL と再生位置、投稿日時など。
- 最初の一手: 元の記事が引用している一次報道（BBC など）を辿って動画のタイトルを得る。動画が削除されていれば、転載された動画、IMDb の雑学欄、動画の説明欄から元の動画 ID を復元する（TsukuCTF23 free_rider）。X では `since:` / `until:` と地名を組み合わせて検索する。
- 情報源: YouTube、X の高度な検索、Telegram の公開チャンネル、地域の行政ニュース、各国の学校名簿。
- 確定のさせ方: 写真の中の場面と、転載された動画のフレームを照らし合わせる。ニュースの日付と投稿の日付が同じかを見る。
- 回答形式の注意: 答えは `?t=秒` 付きの URL。投稿日時は JST に換算するかを確かめる。
- 出典: https://zenn.dev/takumi1001/articles/f859e26cf1bff5 , https://zenn.dev/ryo_a/articles/58496d73d38360

### [OSINT] ユーザー名・メールアドレス・ペーストから人物を辿る
- 見分け方: 一部が伏せられたメールアドレス、ペーストの ID、ユーザー名、名札が出発点になっている。
- 最初の一手: ユーザー名は Sherlock で各サービスを一覧で調べる。ペーストは ID から開き、投稿者名や特徴のあるファイル名を GitHub で検索する（TsukuCTF23 twin）。Gmail は存在確認のツールで候補を絞り、Google アカウントのプロフィール名を引く（TsukuCTF23 hunter。レート制限に注意する）。
- 情報源: Sherlock https://github.com/sherlock-project/sherlock 、Epieos https://epieos.com/ 、GitHub のコード検索、コミット履歴（著者のメールアドレス、削除された秘密情報）。
- 確定のさせ方: 2 つ以上のサービスで同じプロフィールに行き着くかを確かめる。
- 回答形式の注意: 答えは GitHub のユーザー名、名前の一部、会社の URL など。大文字と小文字は表示どおりに書く。
- 出典: https://hackmd.io/@eaint/tsukuctf-2023-writeup , https://hackmd.io/1JZ1d1jLQkidjI0YcfQ18A.md

### [OSINT] ドメイン・WHOIS・ホスティング・Wayback Machine・Web 偵察
- 見分け方: ドメイン名だけが配られる。「当時のページ」「消えたページ」「どこでホストされているか」と問われる。WordPress のサイトが出てくる。
- 最初の一手: JPRS の WHOIS と aguse.jp で、ネームサーバー、IP、逆引きのホスト名を見て、ホスティング事業者を割り出す（TsukuCTF23 mab）。消えたページは Wayback Machine（`https://web.archive.org/web/*/example.com/*`）と archive.today で探す。ライブのサイトが地域ブロックされているときも Wayback で見られる（TsukuCTF25 destroyed）。Web 系の問題では、`/robots.txt`、`/wp-admin` のエラーメッセージ、`X-Redirect-By` ヘッダーからプラグインと版を特定し、その版の CVE を調べる（TsukuCTF25 hidden_wpath）。
- 情報源: https://whois.jprs.jp/ 、https://www.aguse.jp/ 、https://web.archive.org/ 、https://crt.sh/ 、NVD。
- 確定のさせ方: 2 つ以上の情報源で同じ結果になるかを確かめる（NS と逆引き、スナップショットの日付と記事の日付）。
- 回答形式の注意: 答えるのはホスティング事業者のドメインか、社名か。防衛省では CVSS v2 の Base Score を小数 1 桁で答えた。CVE 番号は writeup のリンクでも間違っていることがあるので、自分で確かめる。
- 出典: https://zenn.dev/ryo_a/articles/898d931d21c7ca , https://zenn.dev/ryo_a/articles/58496d73d38360 , https://blog.hamayanhamayan.com/entry/2025/02/02/210427

### [OSINT] 影・太陽・天気から撮影日時を絞る
- 見分け方: 答えが撮影日時で、許容誤差が「分」単位で決まっている（TsukuCTF23 sunset は 1 分、DIVER26 sunny_saturday は 3 分）。
- 最初の一手: 場所を確定したあと、影の向きや日没の位置から、SunCalc で太陽の方位と高度が合う日時を絞る。展示やイベントの会期、写っている時計で範囲を狭める。
- 情報源: SunCalc https://www.suncalc.org/ 、気象庁の過去の気象データ https://www.data.jma.go.jp/stats/etrn/ 、気象衛星の過去画像。
- 確定のさせ方: 晴れか曇りか、人出の多さとも矛盾しないかを確かめる。
- 回答形式の注意: JST か現地時刻か。`YYYY-MM-DD_HH:mm` など区切り文字に注意する。
- 出典: https://zenn.dev/kn1cht/articles/diver-osint-ctf-2026-kn1cht , https://hackmd.io/@eaint/tsukuctf-2023-writeup

### [OSINT] ゲーム・映画・作品の舞台と実在の場所
- 見分け方: ゲームの画面、映画のロケ地、聖地巡礼の写真。
- 最初の一手: レンズで作品を特定し、ゲームの攻略 wiki やロケ地のまとめに書かれている実在の座標を使う（TsukuCTF23 fiction）。
- 情報源: ゲームの wiki、ロケ地のデータベース、各国語のキャプション（location_for_what では中国語の説明文が決め手になった）。
- 確定のさせ方: 作品の場面と実在の場所を見比べる。
- 回答形式の注意: 度分秒は十進数に直す。指定された桁で切り捨てる。作品名は公式の表記で書く。
- 出典: https://zenn.dev/ryo_a/articles/898d931d21c7ca

### [OSINT] マンホール・郵便ポスト・自販機など日本の街の小物
- 見分け方: デザインマンホール、ポストの形や収集時刻の表示、自販機の事業者のステッカーが写っている。
- 最初の一手: マンホールはデザインから自治体を特定する（自治体ごとに図柄が違う）。ポストの収集時刻の表示には取集局の名前が書かれていることがある。どちらも writeup で直接使われた例は少なく、看板と合わせて地域を絞る補助に使う（一般知識）。
- 情報源: マンホールカード https://www.gk-p.jp/mhcard/ 、日本郵便の郵便番号検索 https://www.post.japanpost.jp/zipcode/ 。
- 確定のさせ方: ストリートビューで同じ小物が同じ位置にあるかを見る。
- 回答形式の注意: 郵便番号は、TsukuCTF22 ではハイフンなし、TsukuCTF23 RegexCrossword ではハイフンありだった。問題ごとに逆なので、必ず問題文を確かめる。
- 出典: https://speakerdeck.com/meow_noisy/image-geolocation-novice , https://dev.classmethod.jp/articles/tsukuctf2022-writeup/

---

## 2. 回答形式の癖（まとめ）

| 項目 | 観測された癖 | 対策 |
|---|---|---|
| 座標の区切り | TsukuCTF は `{lat_lon}`（アンダースコア）。例 `12.345_123.456` | 問題文の例をそのまま真似る |
| 桁数 | 同じ大会の中でも、小数第 3 位で四捨五入する問題と、第 4 位で**切り捨て**る問題が混ざる（TsukuCTF25 の schnee と destroyed は 3 桁で四捨五入、rider、buildings、power は 4 桁で切り捨て） | Python で `math.floor(x*10**n)/10**n` を使う。負の座標（南緯や西経）は floor ではなく `math.trunc` で切り捨てる。四捨五入は `Decimal.quantize(ROUND_HALF_UP)` で行う |
| 地点 | 撮影地点、対象物、施設の中心、正門のどれか。TsukuCTF25 destroyed は途中で答えが「正門」に修正された | 問題文の主語を確かめる。迷ったら候補を全部記録しておく |
| 日付 | `YYYY/MM/DD`、JST、和暦は西暦に直す、ゼロ埋め | 撮影日時は OffsetTime を確かめる |
| 郵便番号・電話番号 | ハイフンの有無が問題ごとに違う | 問題文の例に合わせる |
| 名称 | 「駅」「空港」は付けない。公式の表記、現地の文字、ロゴの表記、ヘボン式ローマ字（防衛省）、英語の社名（DIVER） | 公式サイトの表記をコピーする |
| コード類 | IATA の 3 文字か ICAO の 4 文字か、Plus Code は `+` を含む 7 文字、OSM の Way ID は数字だけ、ISO 4217 の通貨コードは空白を入れない | 種類を問題文で確かめる |
| URL | リダイレクト前の URL、`?t=` 付き、ドメインは `www.` を付けるかどうか | 例の形に合わせる |
| 提出回数 | TsukuCTF22 は 10 回まで、TsukuCTF23 は制限なし、DIVER は 1 回だけの問題がある | 回数制限があれば総当たりしない。確信度の高い順に出す |
| 運営の修正 | TsukuCTF23 koi と TsukuCTF25 destroyed は、途中で flag が修正された | 正しいはずの答えが通らなければ、アナウンスを確かめる |

## 3. エージェント向けの道具メモ

- Google マップの URL `@lat,lng,zoom` から座標を取れる。ストリートビューの URL の `@lat,lng` は**カメラの位置**である。対象物の座標は、マップ上で対象を右クリックして取る。
- 度分秒から十進数への変換、切り捨て、四捨五入はローカルの Python で計算し、手で丸めない。
- Overpass Turbo を使えば、ある範囲内のコンビニや歩道橋を一覧にできる（DIVER25、DIVER26）。
- 解けないときは、レンズ以外の画像検索（Bing、Yandex、Baidu）を試す。左右反転した画像や、一部を切り抜いた画像でも検索する。
