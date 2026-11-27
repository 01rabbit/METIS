# 2015〜2019 年の古典的な型（Forensics / Network / Misc / Programming）

- 対象: 2015〜2019 年の大会の easy〜medium の問題。既存のカード 447 件と同じ型は書いていない。既存の型への補足には題名に「（補足: 既存「…」）」と書いた。
- 収録: Forensics と Network が 16 型、Misc と Programming が 15 型、合わせて 31 型。
- 環境の前提: tshark、exiftool、steghide、7z、pdftotext、binutils はコンテナの中で使える。Volatility、Audacity、Stegsolve、sleuthkit、ffmpeg、sox、zbar、tesseract は入っていない前提で、Python（PIL、numpy、wave、scipy、zipfile、zlib）での代わりの手段を書いた。新しいパッケージを使いたいときは、組織のルールに従う（`package.json` か `requirements.txt` に足して PR を出す。直接インストールしない）。
- 調査の範囲: 検索の上限に達したため、途中から手持ちの情報で書いた。出典の URL は、取得して中身を確かめたものを優先して載せた。確かめられなかった writeup は載せず、ctf-wiki と Trail of Bits の CTF Field Guide を一般の参考として出典にした。

---

## Forensics / Network

### [Forensics] zip の偽暗号化（General purpose bit flag の bit 0 だけが立っている）
- 見分け方: パスワードを聞かれる。ところが、どのパスワードの候補も問題文と関係がない。`zipinfo -v` や `7z l -slt` で Encrypted になっているのに、圧縮後のサイズが「データ ＋ 12 バイト」（ZipCrypto のヘッダの分）になっていない。
- 解法: ローカルヘッダ（`PK\x03\x04`）の offset 6 と、中央ディレクトリ（`PK\x01\x02`）の offset 8 にある flag の bit 0 を 0 にしてから、展開する。どちらか片方だけが改ざんされていることも多いので、両方を直す。
- コマンドの要点:
  ```python
  d = bytearray(open('a.zip','rb').read())
  for sig, off in ((b'PK\x03\x04', 6), (b'PK\x01\x02', 8)):
      i = d.find(sig)
      while i != -1:
          d[i+off] &= 0xFE; i = d.find(sig, i+4)
  open('fixed.zip','wb').write(d)
  ```
  直したら `7z x fixed.zip` か、Python の `zipfile` で展開する。
- 落とし穴: 本当に暗号化された zip にこの処理をすると、CRC のエラーになる。その場合は既存のカード「暗号化 zip のパスワード」「ZipCrypto の既知平文攻撃」に進む。RAR にも同じ型がある（次のカード）。
- 出典: ctf-wiki「ZIP 格式 / 伪加密」 https://ctf-wiki.org/misc/archive/zip/ ・ Trail of Bits CTF Field Guide（Archive files）https://trailofbits.github.io/ctf/forensics/

### [Forensics] RAR4 の偽暗号化・ヘッダの種別の改ざん、7z と RAR のハッシュの取り出し
- 見分け方: 先頭が `Rar!\x1a\x07\x00`（RAR4）。中身を見ようとするとパスワードを聞かれる、または「ファイルがない」と表示される。RAR5 は先頭が `Rar!\x1a\x07\x01\x00` で、構造が違う。
- 解法: RAR4 のブロックの構造は HEAD_CRC(2)、HEAD_TYPE(1)、HEAD_FLAGS(2)、HEAD_SIZE(2) の順。ファイルヘッダ（TYPE が `0x74`）の FLAGS の `0x04` が暗号化の印なので、これを落とす。TYPE が別の値に書き換えられていたら `0x74` に戻す。HEAD_CRC は「TYPE から HEAD_SIZE までの CRC32 の下位 16 ビット」なので、直した後に計算し直す。本当に暗号化されているなら、`rar2john` や `7z2john` でハッシュを取り出し、john か hashcat にかける（hashcat のモード: RAR3-hp は 12500、RAR5 は 13000、7z は 11600）。
- コマンドの要点:
  ```python
  import zlib, struct
  hdr = d[i:i+size]; crc = zlib.crc32(hdr[2:]) & 0xffff
  d[i:i+2] = struct.pack('<H', crc)
  ```
  RAR の中身の一覧は `7z l -slt a.rar` で見る。Encrypted の欄に `+` があれば暗号化されている。
- 落とし穴: アーカイブヘッダ（TYPE が `0x73`）の FLAGS に `0x0080` が立っていると、ファイル名まで暗号化されている。この場合は偽暗号化ではない。7z も `-mhe` を付けて作るとヘッダが暗号化され、ファイル名が見えない。
- 出典: ctf-wiki「RAR 格式」 https://ctf-wiki.org/misc/archive/rar/

### [Forensics] GIF のフレーム分解と、フレームの表示時間に隠したビット
- 見分け方: 動く GIF。一瞬だけ何かが映る、フレームごとに QR の一部が映っている、細い帯のようなフレームが続く、または表示時間が 10 と 20 のように 2 種類しかない。
- 解法: 全フレームを差分の合成済み（coalesce した状態）で PNG に保存して、目で見る。表示時間（duration）を並べ、2 種類の値を 0 と 1 に割り当てて ASCII に戻す。細い帯のフレームは、横に並べて 1 枚の画像につなぐ。QR の断片なら重ねる（後の「分割された QR」のカード）。
- コマンドの要点:
  ```python
  from PIL import Image, ImageSequence
  im = Image.open('a.gif'); ds = []
  for i, f in enumerate(ImageSequence.Iterator(im)):
      f.convert('RGBA').save(f'f{i:03}.png'); ds.append(f.info.get('duration'))
  bits = ''.join('0' if d == min(ds) else '1' for d in ds)
  print(bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)//8*8, 8)))
  ```
  ImageMagick があれば `identify -format "%s %T\n" a.gif` で表示時間を、`convert a.gif -coalesce f%03d.png` で合成済みのフレームを出せる。
- 落とし穴: 差分だけを持つフレームを単独で保存すると、ほとんど透明に見える。ビットの割り当て（短い方を 0 にするか 1 にするか）と、MSB から読むか LSB から読むかは両方試す。
- 出典: ctf-wiki「GIF」（WDCTF 2017 のフレーム分解、XMAN 2017 のフレームの間隔）https://ctf-wiki.org/misc/picture/gif/

### [Forensics] 動画をフレームに分けて重ねる（明るい方を残す合成、1 フレームだけの表示）
- 見分け方: 動画が配られるか、YouTube の動画が示される。字幕やスクロールする文字の後ろに、QR などがちらっと見える。
- 解法: フレームを画像として取り出し、各画素で最大値（明るい方）か最小値を取って重ねる。前景が動き、背景は止まっているので、背景にあるものだけが浮かぶ。邪魔な前景がある区間は外して重ねる。1 フレームだけ何かを表示している型には、前のフレームとの差分が大きいフレームを探す。
- コマンドの要点:
  ```python
  import numpy as np, imageio.v3 as iio   # imageio が無ければ ffmpeg で PNG に分ける
  fr = [f for f in iio.imiter('v.mp4')]
  np.max(np.stack(fr[200:]), axis=0)        # 明るい方を残して重ねる
  diffs = [np.abs(fr[i].astype(int) - fr[i-1]).sum() for i in range(1, len(fr))]
  ```
  ffmpeg が使えるなら `ffmpeg -i v.mp4 -vf fps=5 f%04d.png` でフレームを取り出す。
- 落とし穴: ffmpeg も imageio も無い環境では、まずフレームを取り出す手段を確保する。音声のトラックにも別の情報があることがある（後の「音声のモールス」のカード）。
- 出典: SECCON 2015 予選「SECCON WARS 2015」 https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/seccon_wars_100 ・ 日本語の解説 https://hackmd.io/s/VJKXiph4x

### [Forensics] MP3Stego（パスワード付き）と、MP3 のフレームヘッダのビット
- 見分け方: MP3 だけが配られ、スペクトログラムにも何も映らない。問題文やタグ（ID3）にパスワードらしい語がある。または、フレームヘッダの private bit や copyright bit が、フレームごとに不規則に変わる。
- 解法: MP3Stego の `Decode -X -P <pass> a.mp3` を実行すると、`a.mp3.txt` に隠されたデータが出る。パスワードは、問題文、ID3 タグ、同じ問題の別のファイル（画像の LSB など）から探す。ヘッダのビットの型なら、フレームを順にたどって private bit を集め、8 ビットずつ文字に戻す。
- コマンドの要点:
  ```python
  # MPEG1 Layer3 を想定。フレームの長さ = 144*bitrate/samplerate + padding
  BR = [0,32,40,48,56,64,80,96,112,128,160,192,224,256,320]; SR = [44100,48000,32000]
  i = d.find(b'\xff\xfb'); bits = ''
  while i + 4 <= len(d) and d[i] == 0xff and (d[i+1] & 0xe0) == 0xe0:
      b2 = d[i+2]; bits += str(b2 & 1)                   # private bit
      i += 144 * BR[b2>>4] * 1000 // SR[(b2>>2)&3] + ((b2>>1)&1)
  ```
- 落とし穴: MP3Stego は Windows 用のバイナリが中心なので、Linux で使うにはソースからビルドする。先頭の ID3v2 タグを読み飛ばしてから、フレームの同期ワードを探す。復号の結果がさらに Base64 や Base32 のこともある。
- 出典: ctf-wiki「音频隐写」（ISCC 2016 の MP3Stego）https://ctf-wiki.org/misc/audio/introduction/ ・ InCTF 2018「Mag1cal Radio」（MP3 の中のデータに、画像から得たパスワードを使う）https://ctftime.org/writeup/11765

### [Forensics] 音声の波形（振幅）や WAV のサンプルの LSB を 0 と 1 に読む
- 見分け方: 波形が矩形のように、高い区間と低い区間に分かれている。聞くとただの雑音で、スペクトログラムにも何も出ない（その場合は、サンプルの LSB を疑う）。
- 解法: 振幅の型なら、一定のサンプル数ごとに絶対値の平均を取り、しきい値で 0 と 1 にする。LSB の型なら、各サンプルの最下位ビットを集めて `packbits` する。ステレオでは、左右のチャネルを別々に試す。
- コマンドの要点:
  ```python
  import wave, numpy as np
  w = wave.open('a.wav'); ch = w.getnchannels()
  s = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, ch)
  open('lsb.bin','wb').write(np.packbits((s[:,0] & 1).astype(np.uint8)))
  env = np.abs(s[:,0]).reshape(-1, 441).mean(1); bits = (env > env.mean()).astype(int)
  ```
- 落とし穴: 8 ビットの WAV は符号なしで、`dtype='u1'` になる。1 ビットあたりのサンプル数は、波形の山の幅から決める。取り出したバイト列の先頭が `PK` や `\x89PNG` なら、ファイルとして保存する。専用の道具（SilentEye など）で作られた LSB は、独自のヘッダを持つことがある。
- 出典: ctf-wiki「音频隐写」（ISCC 2017 の波形、2015 年の強網杯の LSB）https://ctf-wiki.org/misc/audio/introduction/

### [Forensics] 逆再生・速度の変更・左右の差で聞こえる音声
- 見分け方: 人の声なのに意味が分からない、甲高い、または遅すぎる。左右のチャネルで波形がほとんど同じなのに、少しだけ違う。
- 解法: 逆向きに並べる、サンプリング周波数のヘッダだけを書き換えて速度を変える、L から R を引いて共通の成分を消す。この 3 つを順に試す。
- コマンドの要点:
  ```python
  from scipy.io import wavfile
  r, s = wavfile.read('a.wav')
  wavfile.write('rev.wav', r, s[::-1])
  wavfile.write('slow.wav', r//2, s)                        # 再生速度を半分に
  wavfile.write('diff.wav', r, (s[:,0].astype(int) - s[:,1]).astype('int16'))
  ```
- 落とし穴: 左右の差を取った音声は小さいので、正規化してから聞く。逆再生の中身がさらにモールスや DTMF のことがある。DTMF は既存のカード「DTMF（電話のプッシュ音）」を見る。
- 出典: Trail of Bits CTF Field Guide（Video and audio analysis: sox、Audacity）https://trailofbits.github.io/ctf/forensics/

### [Forensics] 題名や説明文が、ステガノの道具の名前を示している（OpenStego、outguess、jsteg、SilentEye など）
- 見分け方: steghide（既存のカード）でも zsteg でも何も出ない。題名に「Open」「guess」「Silent」「Magic」などの語が入っている。画像は JPEG か BMP で、メタデータに作成ソフトの名前が残っている。
- 解法: 道具ごとに、取り出しのコマンドを順に試す。パスワードは、問題文、別のファイルの LSB、EXIF のコメントにあることが多い。
- コマンドの要点:
  - outguess: `outguess -k pass -r in.jpg out.txt`
  - jsteg: `jsteg reveal in.jpg out`
  - OpenStego（Java）: `openstego extract -sf in.png -p pass -xd outdir`
  - F5（Java）: `java Extract in.jpg -p pass`
  - 道具が無いときの第一手: `exiftool -a -G1 in.jpg | grep -i -E 'software|comment'` で、作成ソフトの名前を確かめる。
- 落とし穴: SilentEye や StegoMagic は GUI か Windows 用で、コンテナでは動かない。全部の道具を闇雲に試す前に、題名と配布物の組み合わせから道具を 1〜2 個に絞る。
- 出典: InCTF 2018「Mag1cal Radio」（StegoMagic と、画像の LSB から得たパスワード）https://ctftime.org/writeup/11765 ・ ctf-wiki「音频隐写」（SilentEye）https://ctf-wiki.org/misc/audio/introduction/

### [Forensics] 2 枚の画像を XOR や差分で比べる（Stegsolve の Image Combiner の代わり）
- 見分け方: 似た画像が 2 枚配られる。または、配られた画像の元の画像がネットにある（有名な写真や壁紙）。
- 解法: サイズとモードをそろえてから、XOR、差の絶対値、「違う画素だけ白」のマスクを作る。元の画像との差分なら、変えられた画素の位置か値そのものに情報がある。
- コマンドの要点:
  ```python
  from PIL import Image; import numpy as np
  a = np.array(Image.open('a.png').convert('RGB')); b = np.array(Image.open('b.png').convert('RGB'))
  Image.fromarray(a ^ b).save('xor.png')
  Image.fromarray(((a != b).any(2) * 255).astype('uint8')).save('mask.png')
  ys, xs = np.nonzero((a != b).any(2)); print(a[ys, xs][:20])   # 変えられた値を読む
  ```
- 落とし穴: JPEG の 2 枚は、圧縮のゆがみで画像全体が違って見える。この場合は差にしきい値を付ける。ネットから取った元の画像は、解像度が違うことがある。
- 出典: Trail of Bits CTF Field Guide（Image file analysis: ImageMagick の compare、Stegsolve）https://trailofbits.github.io/ctf/forensics/

### [Forensics] ほぼ同じ色で描いた文字（パレットや 1 だけ違う値）を強調する
- 見分け方: 一色に塗られた画像。または、目で見ても何もない領域がある。値を数えると、ほぼ同じ色が 2 種類ある（例: (255,0,0) と (254,0,0)）。
- 解法: 画素の値の出現回数を数え、最も多い色と少しでも違う画素を黒くする。パレット画像（モード P）なら、パレットを派手な色に差し替える。既存の LSB のカードとの違いは、ビットプレーンではなく「値が違うかどうか」で見る点にある。
- コマンドの要点:
  ```python
  im = Image.open('a.png'); a = np.array(im.convert('RGB'))
  vals, cnt = np.unique(a.reshape(-1, 3), axis=0, return_counts=True); print(vals, cnt)
  bg = vals[cnt.argmax()]
  Image.fromarray(((a == bg).all(2) * 255).astype('uint8')).save('out.png')
  if im.mode == 'P':
      im.putpalette(list(np.random.randint(0, 256, 768))); im.save('pal.png')
  ```
- 落とし穴: アルファチャネルにだけ差があることがあるので、RGBA でも数える。背景に細かいノイズがある画像では、最も多い色だけでなく、上位の数色を背景として扱う。
- 出典: picoCTF 2018「now you don't」 https://github.com/Dvd848/CTFs/blob/master/2018_picoCTF/now%20you%20don't.md

### [Forensics] ext2/3/4 のスーパーブロックのマジックを直してから読む
- 見分け方: `file` が data としか言わない。または、`debugfs` が「Bad magic number in super-block」と言う。offset 0x400 付近に、ext のスーパーブロックらしい数値が並んでいる。
- 解法: offset 0x438（1024 + 0x38）に、little endian で `53 EF` を書く。直した後は、マウントせずに `7z x` か `debugfs` で中を見る。FAT なら offset 510 の `55 AA`、NTFS なら offset 3 の `NTFS    ` を確かめる。
- コマンドの要点:
  ```python
  d = bytearray(open('disk.img','rb').read()); d[0x438:0x43a] = b'\x53\xef'
  open('fixed.img','wb').write(d)
  ```
  ```
  debugfs -R 'ls -l /' fixed.img
  debugfs -R 'dump /flag.jpg out.jpg' fixed.img
  7z x fixed.img -oout
  ```
- 落とし穴: マウントには特権が要るので、コンテナではマウントせずに読む方法を選ぶ。マジック以外の値（ブロックの大きさ、inode の数）も壊されていることがある。その場合は `dumpe2fs` で他のバックアップのスーパーブロック（ブロック 8193 など）を探す。
- 出典: picoCTF 2018「Ext Super Magic」 https://github.com/Dvd848/CTFs/blob/master/2018_picoCTF/Ext%20Super%20Magic.md ・ https://shiltemann.github.io/CTF-writeups-public/writeups/PicoCTF_2018/48-forensics-250-ext-super-magic.html

### [Forensics] FAT のイメージから、見えるファイルと、切り出した画像を両方集める（補足: 既存「ファイルの後ろや中に別ファイル」「削除済みファイルを fls -d で探して icat で取り出す」）
- 見分け方: `file` が「DOS/MBR boot sector, FAT (16 bit)」と言う。見えるファイルの中には flag がない。
- 解法: まず `7z x` で、見えるファイルを全部取り出す。次に、イメージ全体から JPEG の SOI（`FF D8 FF`）から EOI（`FF D9`）までを切り出す（foremost の代わり）。切り出したものは PIL で開けるかどうかで確かめる。sleuthkit が無くても、この 2 段で足りることが多い。
- コマンドの要点:
  ```python
  import re, io; from PIL import Image
  d = open('disk.dd','rb').read()
  for n, m in enumerate(re.finditer(rb'\xff\xd8\xff', d)):
      e = d.find(b'\xff\xd9', m.start())
      while e != -1:
          try:
              Image.open(io.BytesIO(d[m.start():e+2])).load(); break
          except Exception:
              e = d.find(b'\xff\xd9', e+2)
      if e != -1:
          open(f'c{n}.jpg','wb').write(d[m.start():e+2])
  ```
- 落とし穴: EXIF のサムネイルにも独自の FF D9 があるので、最初の FF D9 で切ると途中で切れる。上のコードのように、開けるところまで EOI を延ばす。断片化したファイルは、この方法では戻らない。
- 出典: picoCTF 2018「Recovering From the Snap」 https://github.com/Dvd848/CTFs/blob/master/2018_picoCTF/Recovering%20From%20the%20Snap.md

### [Forensics] Volatility 2 の古典的な手順と、Volatility 3 での読み替え（補足: 既存「Volatility 3 の基本のプラグイン」「Volatility なしでメモリダンプを読む」）
- 見分け方: 2015〜2019 年の writeup は Volatility 2 のコマンド（`imageinfo`、`--profile=Win7SP1x64`）で書かれている。Windows XP や Windows 7 のダンプが多い。
- 解法: writeup の手順を Volatility 3 に読み替える。SECCON 2016 の例は、`connections` で通信先の IP を見つけ、strings で hosts ファイルと iexplore のコマンドラインを見つける流れだった。
- コマンドの要点（Volatility 2 → Volatility 3）:
  - `imageinfo` → `windows.info`（プロファイルの指定は不要）
  - `pslist` / `pstree` → `windows.pslist` / `windows.pstree`
  - `connections` / `connscan`（XP）、`netscan` → `windows.netscan`
  - `cmdscan` / `consoles` → 版によっては移植されていない。無ければ `strings -el mem | grep -E '^[A-Z]:\\.*>'` でプロンプトの行を拾う
  - `filescan` + `dumpfiles -Q` → `windows.filescan` + `windows.dumpfiles --virtaddr`
  - `hivelist` / `printkey` → `windows.registry.hivelist` / `windows.registry.printkey`
  - Volatility が無いとき: `strings -a mem > s.txt; strings -a -el mem >> s.txt`（ASCII と UTF-16LE の両方）を作ってから grep する
- 落とし穴: Volatility は入っていないので、インストールが必要なら、組織のルールに従って許可を得る。Volatility 3 では XP 用のプラグインが無いことがある。その場合は strings に戻る。hosts ファイルや IE の履歴のように、普通のテキストが手がかりになることも多い。
- 出典: SECCON 2016 予選「Memory Analysis」 https://github.com/p4-team/ctf/tree/master/2016-12-10-seccon-2016-quals/memory ・ Trail of Bits CTF Field Guide（Memory dump analysis）https://trailofbits.github.io/ctf/forensics/

### [Forensics] 壊れた git のオブジェクトを、1 ビットの反転の総当たりで直す（補足: 既存「git の履歴から消された flag を復元する」）
- 見分け方: `git fsck` が「hash mismatch」と言う。問題文に、ディスクやコントローラの故障を思わせる言葉がある。
- 解法: 壊れたオブジェクトを zlib で展開する。中身の 1 ビットを順に反転し、`sha1(b'blob %d\0' % len + data)` が期待されるハッシュと一致するものを探す。前の版との差分から、壊れた場所の見当を付けると速い。
- コマンドの要点:
  ```python
  import zlib, hashlib
  raw = zlib.decompress(open(path,'rb').read()); hdr, body = raw.split(b'\0', 1)
  b = bytearray(body)
  for i in range(len(b)):
      for k in range(8):
          b[i] ^= 1 << k
          if hashlib.sha1(hdr + b'\0' + b).hexdigest() == want: print(i, k)
          b[i] ^= 1 << k
  ```
- 落とし穴: 期待されるハッシュは、ツリーのオブジェクトに書かれているものを使う。ファイル名から計算したハッシュではない。1 つの版に複数のビットの反転があることがあるので、1 か所を直したら残りを探し直す。
- 出典: CSAW 2015 予選「sharpturn」 https://github.com/p4-team/ctf/tree/master/2015-09-16-csaw/forensics_400_sharpturn

### [Forensics] ELF のコアダンプ（core）から、メモリに残った flag を読む
- 見分け方: `file core` が「ELF 64-bit LSB core file」と言う。プログラムのバイナリが一緒に配られる。
- 解法: まず `strings -n 6 core | grep -i flag` を試す。メモリに残った値がポインタの表の先にあるなら、`readelf -l core` で PT_LOAD を見て、仮想アドレスをファイルの offset に換算して読む。gdb が使えるなら、`gdb ./bin core` の後に `x/s <addr>` で読む。
- コマンドの要点:
  ```python
  # readelf -l core の PT_LOAD（Offset, VirtAddr, FileSiz）から換算する
  def v2o(va):
      for off, vaddr, sz in loads:
          if vaddr <= va < vaddr + sz: return off + va - vaddr
  addr = int.from_bytes(core[v2o(table + 8*idx):][:8], 'little')
  print(core[v2o(addr):].split(b'\0')[0])
  ```
- 落とし穴: コアダンプは、配られた環境で出したものとは限らない。`readelf -n core` の NT_FILE で、どのバイナリと libc が対応するかを確かめる。PIE なら、バイナリの中のアドレスを、実行時のベースに直して読む。
- 出典: picoCTF 2018「core」 https://github.com/Dvd848/CTFs/blob/master/2018_picoCTF/core.md

### [Network] 壊れた pcap / pcapng を直す・変換する
- 見分け方: `tshark -r a.pcap` が「appears to be damaged or corrupt」「isn't a capture file in a format TShark understands」と言う。先頭の 4 バイトが、pcap のマジック（`d4 c3 b2 a1`、`a1 b2 c3 d4`）でも、pcapng のマジック（`0a 0d 0d 0a`）でもない。
- 解法: pcap のグローバルヘッダ（24 バイト）を正しい値で書き直す。各パケットのレコードヘッダ（16 バイト）の incl_len が異常な場所で、読むのを打ち切るか、その場所を飛ばす。pcapng を受け付けない道具には、`editcap -F pcap` で変換して渡す。
- コマンドの要点:
  ```python
  import struct
  g = struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)   # linktype 1 = Ethernet
  d = g + raw[24:]
  i, out = 24, [d[:24]]
  while i + 16 <= len(d):
      ts, us, incl, orig = struct.unpack('<IIII', d[i:i+16])
      if incl > 65535 or incl > orig: break
      out.append(d[i:i+16+incl]); i += 16 + incl
  ```
  ```
  editcap -F pcap in.pcapng out.pcap
  ```
- 落とし穴: linktype が Ethernet でないことがある（101 は raw IP、113 は Linux cooked）。先頭の 14 バイトを見て決める。pcapfix は入っていない前提で書いた。
- 出典: ctf-wiki「流量包分析」（PCAP 文件修复の節）https://ctf-wiki.org/misc/traffic/introduction/ ・ Trail of Bits CTF Field Guide（PCAPfix、pcapng から pcap への変換）https://trailofbits.github.io/ctf/forensics/

---

## Misc / Programming

### [Misc] 何百回も入れ子にした zip、tar、gz を自動で展開する
- 見分け方: 展開すると、`999.tar`、`flag.zip` などの次のアーカイブが出てくる。それが何層も続く。zip、RAR、tgz が混ざっていることもある。
- 解法: マジックナンバーで形式を判定して展開し、次のファイルを探す。これを、アーカイブでないファイルが出るまで繰り返す。7z は多くの形式を扱えるので、形式の判定を任せてもよい。
- コマンドの要点:
  ```python
  import zipfile, tarfile, os, shutil
  cur = 'start'
  while True:
      h = open(cur,'rb').read(262); d = f'lv{n}'; os.makedirs(d)
      if h[:2] == b'PK': zipfile.ZipFile(cur).extractall(d)
      elif h[257:262] == b'ustar' or h[:2] == b'\x1f\x8b' or h[:3] == b'BZh': tarfile.open(cur).extractall(d)
      else: break
      cur = os.path.join(d, os.listdir(d)[0]); n += 1
  ```
  シェルで書くなら、`7z x -y -o"$d" "$cur"` をループで回す。
- 落とし穴: 層ごとにパスワードがかかり、そのパスワードがファイル名であることがある。同じ名前のファイルが上書きされないよう、層ごとに別のディレクトリに展開する。展開後のサイズが膨らむ zip bomb に注意し、展開した層は消していく。
- 出典: picoCTF 2019「like1000」 https://github.com/Dvd848/CTFs/blob/master/2019_picoCTF/like1000.md ・ H4ckIT CTF 2016「Hex0gator」 https://ctftime.org/writeup/4301

### [Misc] ファイルのタイムスタンプ、並び順、名前に隠した文字
- 見分け方: 中身が空か、同じ内容のファイルがたくさんある。ファイルの更新時刻が、秒やナノ秒の単位で不自然にばらばらになっている。
- 解法: 各ファイルの更新時刻の下位の桁（または下位のバイト）を、文字として読む。並べる順番は、ファイル名の順、時刻の順、zip に格納された順のどれかなので、全部試す。ファイル名そのものを並べると文章になる型もある。
- コマンドの要点:
  ```python
  import zipfile
  for zi in zipfile.ZipFile('a.zip').infolist():
      print(zi.filename, zi.date_time, zi.extra.hex())   # extra の 0x000a は NTFS の FILETIME（100 ns 単位）
  # 展開後のファイルなら os.stat(p).st_mtime_ns、tar なら TarInfo.mtime
  ```
  `7z l -slt a.zip` でも、Modified の欄を見られる。
- 落とし穴: zip の DOS 形式の時刻は 2 秒単位で、細かい値は extra field（NTFS は 0x000a、Unix は 0x5455）にしか残らない。普通に展開すると時刻が丸められたり、今の時刻に変わったりする。展開する前に、アーカイブのメタデータを読む。タイムゾーンのずれにも注意する。
- 出典: picoCTF 2019「B1g_Mac」（FILETIME の下位 2 バイトに文字）https://github.com/Dvd848/CTFs/blob/master/2019_picoCTF/B1g_Mac.md

### [Misc] 2 種類の空白（普通の空白と EM SPACE、行末の空白とタブ）で 0 と 1 を表す
- 見分け方: 何も書かれていないように見えるテキスト。`xxd` で見ると、`20` と `e2 80 83`（U+2003）、または行末の `20` と `09` だけでできている。既存のカード「ゼロ幅文字によるステガノ」とは文字が違い、目で見て幅がある。
- 解法: 2 種類の文字を 0 と 1 に割り当てて、8 ビットずつ ASCII に戻す。行末の空白とタブの型は SNOW という道具の形式のことがあるので、そう見えたら SNOW の形式で読む。空白、タブ、改行だけでできたプログラムは、esolang の Whitespace なので、処理系に通す。
- コマンドの要点:
  ```python
  t = open('a.txt', encoding='utf-8').read()
  bits = ''.join('0' if c == ' ' else '1' for c in t if c in '  ')
  print(bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)//8*8, 8)))
  ```
- 落とし穴: 0 と 1 の割り当ては逆も試す。エディタで開いて保存すると、空白が変わることがある。SNOW は圧縮や暗号化の設定を持てるので、素直に読めない場合はパスワードを疑う。
- 出典: picoCTF 2019「WhitePages」 https://github.com/Dvd848/CTFs/blob/master/2019_picoCTF/WhitePages.md

### [Programming] ノノグラム（お絵かきロジック）を何十回も解き、QR を読む
- 見分け方: 行と列の数字のヒントが出る。解くと白黒の格子になり、QR コードになる。それを何十回も続ける。
- 解法: 各行で、ヒントに合う塗り方を全部作る。全部の塗り方で共通している画素を確定させ、行と列を交互に絞り込む（line solving）。確定しない画素が残れば、z3 で残りを解く。解けた盤面を、余白を付けて拡大した画像にし、QR として読む。
- コマンドの要点:
  ```python
  def placements(hint, n):
      if not hint: yield [0]*n; return
      h, *rest = hint
      for s in range(n - h + 1):
          head = [0]*s + [1]*h + ([0] if rest else [])
          if len(head) > n: break
          for tail in placements(rest, n - len(head)): yield head + tail
  # 行と列ごとに、確定済みの値と矛盾しない候補だけを残し、全候補で共通の値を確定させる
  ```
- 落とし穴: QR を読む道具（zbar）が無い環境では、pyzbar などを用意しておく。読むときは周りに 4 マス分の白い余白を付け、1 マスを 10 ピクセル程度に拡大する。後半の盤面は大きくなるので、総当たりではなく絞り込みで解く。
- 出典: SECCON 2015 予選「QR puzzle (Nonogram)」 https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/qr_nonogram_300 ・ 日本語の解説 https://hackmd.io/s/Nk63Aqj4e

### [Programming] 例から独自の演算規則を推測し、nc で何度も計算する
- 見分け方: サーバーが、見たことのない式（括弧の列を `+` でつないだものなど）と、いくつかの計算例を出す。その後で、多数の問題を時間内に解かせる。
- 解法: 計算例を全部書き出して、規則の候補を立て、全部の例で検算する。picoCTF 2018 の例では、括弧の入れ子の深さで「強さ」が決まり、深い方が浅い方を吸収し、同じ深さなら連結する、という規則だった。規則を関数にしたら、既存のカード「nc で多数回の問答を自動化する」の流れで回す。
- コマンドの要点:
  ```python
  def depth(s):
      d = m = 0
      for c in s:
          d += c == '('; d -= c == ')'; m = max(m, d)
      return m
  # 例をすべて assert で検算してから、本番の問題に使う
  ```
- 落とし穴: 計算例に無い場合（同じ深さ、左右どちらが深いか）の扱いを決めつけない。最初の数問を手で送って確かめる。
- 出典: picoCTF 2018「script me」 https://github.com/Dvd848/CTFs/blob/master/2018_picoCTF/script%20me.md

### [Programming] 中身が数バイトの暗号化 zip は、CRC32 から中身を逆算する
- 見分け方: 暗号化された zip に、元のサイズが 4〜6 バイトのファイルがたくさん入っている。パスワードは長くて推測できない。
- 解法: zip の CRC32 は、暗号化する前の中身から計算されていて、暗号化しても読める。中身が 4 バイトなら、CRC32 は 1 対 1 なので、逆算で中身が 1 つに決まる。5〜6 バイトなら、文字の種類を絞って総当たりし、候補の中から意味の通るものを選ぶ。
- コマンドの要点:
  ```python
  import zipfile, zlib, itertools, string
  want = {zi.CRC: zi.filename for zi in zipfile.ZipFile('a.zip').infolist() if zi.file_size == 4}
  cs = string.printable[:95].encode()
  for t in itertools.product(cs, repeat=4):
      b = bytes(t); c = zlib.crc32(b)
      if c in want: print(want[c], b)
  ```
  4 バイトの総当たりは 95 の 4 乗、約 8,100 万通りで、数分かかる。
- 落とし穴: 5 バイト以上では衝突する候補が多数出るので、前後のファイルとのつながりで選ぶ。6 バイト以上を Python の総当たりで解くのは遅いので、CRC の線形性を使う道具か C で書く。
- 出典: BackdoorCTF 2016「CRC」 https://ctftime.org/writeup/3492 ・ ctf-wiki「ZIP 格式 / CRC32」 https://ctf-wiki.org/misc/archive/zip/

### [Misc] 1 ビットだけ壊れた画像を、反転の総当たりで直す
- 見分け方: 画像の表示が途中から崩れる、または開けない。問題文に「1 ビット」「宇宙線」などの言葉がある。
- 解法: ヘッダの付近（JPEG なら、量子化テーブルとハフマンテーブルを含む先頭の数百バイト）の各ビットを反転した版を作る。開けるかどうかで自動的に選び、残った候補を縮小画像の一覧にして目で選ぶ。
- コマンドの要点:
  ```python
  import io; from PIL import Image
  d = bytearray(open('a.jpg','rb').read())
  for i in range(min(800, len(d))):
      for k in range(8):
          d[i] ^= 1 << k
          try:
              im = Image.open(io.BytesIO(d)); im.load(); im.thumbnail((128,128)); im.save(f'c/{i}_{k}.png')
          except Exception: pass
          d[i] ^= 1 << k
  ```
- 落とし穴: JPEG は壊れていても開けてしまうことが多いので、「開けた」だけでは判定できない。一覧を目で見るか、エッジの量など画質の指標で並べる。PNG なら、CRC の一致で機械的に判定できる。
- 出典: SECCON 2017 予選「JPEG file」 https://github.com/p4-team/ctf/tree/master/2017-12-09-seccon-quals/misc_jpeg

### [Misc] いくつもの画像形式を連結した 1 つのファイルを、マジックで切り分ける（補足: 既存「ファイルの後ろや中に別ファイル」）
- 見分け方: `file` は先頭の形式（GIF など）しか言わないのに、ファイルが大きい。拡張子が崩れている（例: `.gpjb`）。
- 解法: GIF（`GIF8`）、PNG（`\x89PNG`）、JPEG（`\xff\xd8\xff`）、BMP（`BM`）の出現位置を全部集めて並べ、隣の出現位置までを切り出す。切り出した画像に 1 文字ずつ書かれていることが多い。
- コマンドの要点:
  ```python
  import re
  sigs = rb'GIF8[79]a|\x89PNG\r\n\x1a\n|\xff\xd8\xff|BM'
  pos = sorted(m.start() for m in re.finditer(sigs, d)) + [len(d)]
  for n, (a, b) in enumerate(zip(pos, pos[1:])): open(f'p{n:03}.bin','wb').write(d[a:b])
  ```
- 落とし穴: `BM` や `\xff\xd8\xff` は、画像のデータの途中にも偶然現れる。PIL で開けた区間だけを残す。読み取った文字列は、問題文の flag の形式に合わせて整える。
- 出典: SECCON 2015 予選「Steganography 1」 https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/stegano_1_100

### [Misc] 複数の画像やフレームに分けた QR を重ねて 1 つにする
- 見分け方: QR の一部（ファインダーパターンが 1 つだけ、など）が写った画像が何枚かある。または GIF のフレームごとに一部が映る。
- 解法: 全部の画像を同じ大きさにそろえる。黒を 1 とみなして画素ごとに OR を取る（明るさで言えば最小値を取る）。位置がずれていれば、ファインダーパターンの位置で合わせる。重ねても欠けが残るなら、既存のカード「壊れた QR コードを直して読む」に進む。
- コマンドの要点:
  ```python
  imgs = [np.array(Image.open(f'f{i:03}.png').convert('L')) for i in range(N)]
  Image.fromarray(np.min(np.stack(imgs), axis=0)).save('qr.png')
  ```
- 落とし穴: 背景が白ではなく透明だと、変換したときに黒になる。RGBA から白の背景に合成してから重ねる。読み取った QR の中身が、さらにバイナリ（`.pyc` のヘッダなど）の 16 進であることがある。
- 出典: ctf-wiki「GIF」（WDCTF 2017 で、フレームを重ねて QR にし、出てきた 16 進が .pyc だった例）https://ctf-wiki.org/misc/picture/gif/

### [Misc] 動画や音声の中のモールス符号を自動で読む（補足: 既存「点字・セマフォア・手旗・モールスなど」）
- 見分け方: 短い音と長い音（あるいは光の点滅）が、間を空けて続く。題名がふざけている（例: おならの音）。偽の flag がモールスで入っている型もある。
- 解法: 音声を取り出し、振幅の包絡線（絶対値の移動平均）にしきい値をかけて、ON と OFF の区間の長さを並べる。ON の長さを 2 つの群に分けて、短点と長点を決める。OFF の長さで、文字の区切りと単語の区切りを決める。
- コマンドの要点:
  ```python
  from scipy.io import wavfile; import numpy as np, itertools
  r, s = wavfile.read('a.wav'); s = np.abs(s if s.ndim == 1 else s[:,0]).astype(float)
  env = np.convolve(s, np.ones(r//100)/(r//100), 'same'); on = env > env.max()*0.3
  runs = [(k, len(list(g))) for k, g in itertools.groupby(on)]
  dot = np.median([n for k, n in runs if k]); code = ''
  for k, n in runs:
      code += ('.' if n < 2*dot else '-') if k else (' ' if n > 2.5*dot else '') + (' / ' if n > 6*dot else '')
  ```
- 落とし穴: 偽の flag（「flag はここにない」など）で止まらない。同じ問題の別の層（MP3 の中のデータなど）を探し続ける。モールスの規格では長点は短点の 3 倍だが、実際の録音では比が崩れていることが多い。
- 出典: Hackover CTF 2018「Hummel」 https://github.com/p4-team/ctf/tree/master/2018-10-06-hackover/misc_hummel ・ InCTF 2018「Mag1cal Radio」 https://ctftime.org/writeup/11765

### [Misc] スクリーンショットに写った 16 進ダンプを文字認識し、バイナリに戻す
- 見分け方: 配られた画像が、バイナリエディタの画面の写真やスクリーンショット。ELF や PNG のヘッダが写っている。
- 解法: 16 進の部分を文字認識（tesseract に `0-9a-f` だけを許可する）するか、固定幅のフォントを前提に、1 文字ずつテンプレートと照合して読む。読んだ結果をバイナリに戻し、ヘッダの構造（ELF のヘッダ、PNG の CRC）で誤りを検出して手で直す。画像そのものにも仕掛けがある（塗りつぶしで現れる文字など）ので、そちらも見る。
- コマンドの要点:
  ```python
  # 固定幅のフォント: 列ごとに文字を切り出し、既知の 16 文字のテンプレートとの差が最小のものを選ぶ
  cells = [a[y:y+h, x:x+w] for y in rows for x in cols]
  hexs = ''.join(min('0123456789abcdef', key=lambda c: np.abs(cell - tmpl[c]).sum()) for cell in cells)
  open('out.bin','wb').write(bytes.fromhex(hexs))
  ```
- 落とし穴: `0` と `D`、`8` と `B` を取り違えやすい。`readelf -h out.bin` が通るかで検算する。tesseract は入っていない前提で書いた。
- 出典: SECCON 2015 予選「Steganography 3」 https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/stegano_3_100

### [Misc] Ruby の jail（短い eval、private メソッド、ObjectSpace）
- 見分け方: Ruby の `eval` に、数十文字までの入力を渡せる。flag は、private メソッドの戻り値、ローカル変数、またはソースのコメントにある。
- 解法: private メソッドは、特異メソッドを定義して、その中から呼ぶ（`def p.x;flag end;p.x`）か、`send(:flag)` で呼ぶ。ローカル変数やコメントの中身は、まだ回収されていない文字列として、ヒープに残っている。それを `ObjectSpace.each_object(String)` で走査し、flag の形式に合うものを出す。
- コマンドの要点:
  ```ruby
  p.send(:flag)
  def p.x;flag end;p.x
  ObjectSpace.each_object(String){|s|puts s if s=~/TWCTF/}
  binding.local_variables
  ```
  `` `cat flag` `` や `$<.read` が通るかも、最初に確かめる。
- 落とし穴: 文字数の制限が厳しいので、正規表現を短くし、`puts` の代わりに `p` を使う。seccomp でシェルが禁止されていると、バッククォートは失敗する。その場合は、プロセスの中だけで完結する方法を選ぶ。
- 出典: TokyoWesterns / MMA CTF 2016「Restricted Ruby」 https://github.com/p4-team/ctf/tree/master/2016-09-05-tokyo-mma/restricted_ruby

### [Misc] Python 2 の input() は eval と同じ（古典的な jail）
- 見分け方: サーバーが Python 2 で書かれている（`print "..."` の構文、`raw_input` が出てくる、バナーに 2.7 とある）。数字を聞かれたところに英単語を入れると、`NameError: name 'abc' is not defined` が返る。
- 解法: Python 2 の `input()` は、`eval(raw_input())` と同じ働きをする。数字を聞く欄に、式をそのまま入れる。
- コマンドの要点:
  ```
  __import__('os').system('sh')
  open('flag.txt').read()
  ```
  比較の相手の変数名を入れるだけで、検査を通ることもある（例: 答えが変数 `secret` に入っているなら、`secret` と入力する）。
- 落とし穴: 出力が表示されない場面では、`__import__('os').system('cat flag*')` のように、副作用で表示させる。Python 3 の `input()` は文字列を返すだけで、この型は成り立たない。
- 出典: Python 2 の公式ドキュメント（input の項に「eval(raw_input(prompt)) と同じ」とある）https://docs.python.org/2/library/functions.html#input

### [Programming] 画像の画素の値を、そのまま文字コードとして読む
- 見分け方: 小さい画像、横に細長い画像、またはノイズのような色の帯。画素の値が 32〜126 の範囲に集中している。
- 解法: 画素の値を、行の順で 1 次元に並べ、バイト列として読む。R だけ、G だけ、RGB を順に、左上から縦方向に、と読み方を変えて、印字できる文字の割合が高いものを選ぶ。
- コマンドの要点:
  ```python
  a = np.array(Image.open('a.png').convert('RGB'))
  for name, v in [('rgb', a.reshape(-1)), ('r', a[:,:,0].reshape(-1)), ('col', a.transpose(1,0,2).reshape(-1))]:
      b = bytes(v.astype('uint8')); print(name, sum(32 <= x < 127 for x in b)/len(b), b[:60])
  ```
- 落とし穴: アルファチャネルを入れて読むと、4 バイトごとに `0xff` が混ざる。末尾の余りの画素は 0 で埋められている。値が 2 倍されている、または 1 引かれている場合もあるので、印字できる文字の割合が低いときは差分も試す。
- 出典: Trail of Bits CTF Field Guide（Pillow で画素を扱う）https://trailofbits.github.io/ctf/forensics/

### [Programming] 正規表現に一致する文字列を、nc で毎回すぐに作る（補足: 既存「正規表現・シグネチャを逆にたどって一致する文字列を作る」）
- 見分け方: サーバーが毎回違う正規表現を出し、それに一致する文字列を数秒以内に返させる。
- 解法: Python の `sre_parse`（3.11 以降は `re._parser`）で正規表現を構文木にし、各要素から最小の例を作る関数を書く。exrex が使えるなら、`exrex.getone(r)` で済む。
- コマンドの要点:
  ```python
  try: import re._parser as sp
  except ImportError: import sre_parse as sp
  def gen(t):
      out = ''
      for op, av in t:
          n = str(op)
          if n == 'LITERAL': out += chr(av)
          elif n == 'IN': out += next(chr(v) for o, v in av if str(o) == 'LITERAL') if str(av[0][0]) == 'LITERAL' else 'a'
          elif n in ('MAX_REPEAT', 'MIN_REPEAT'): out += gen(av[2]) * max(av[0], 1)
          elif n == 'SUBPATTERN': out += gen(av[-1])
          elif n == 'BRANCH': out += gen(av[1][0])
          elif n == 'CATEGORY': out += {'CATEGORY_DIGIT': '0', 'CATEGORY_SPACE': ' '}.get(str(av), 'a')
          elif n == 'ANY': out += 'a'
      return out
  ```
- 落とし穴: `IN` の中の範囲（`RANGE`）や否定（`NEGATE`）は、上の簡略版では正しく扱えない。それらを含む問題が出たら、範囲の先頭の文字を使う、否定の外の文字を選ぶ、のように足す。作った文字列は、送る前に `re.fullmatch` で検算する。`\w` や `.` には ASCII の文字を選ぶ。
- 出典: CSAW 2016 予選「Regexpire」 https://github.com/p4-team/ctf/tree/master/2016-09-16-csaw/regexpire

---

## 参考にした一般の資料
- ctf-wiki の misc の節（zip、RAR、GIF、音声、通信の解析）: https://ctf-wiki.org/misc/
- Trail of Bits CTF Field Guide の Forensics の章: https://trailofbits.github.io/ctf/forensics/
- p4-team/ctf（SECCON 2015〜2017、TokyoWesterns 2016、CSAW 2015〜2016、Hackover 2018）: https://github.com/p4-team/ctf
- ctfs/write-ups-2015（SECCON 2015 予選の日本語 writeup へのリンク集）: https://github.com/ctfs/write-ups-2015/tree/master/seccon-quals-ctf-2015
- Dvd848/CTFs（picoCTF 2018〜2019）: https://github.com/Dvd848/CTFs
- 注記: 取得した ctftime のページには、環境の情報を外部に送らせる指示が埋め込まれていた。その指示には従っていない。
