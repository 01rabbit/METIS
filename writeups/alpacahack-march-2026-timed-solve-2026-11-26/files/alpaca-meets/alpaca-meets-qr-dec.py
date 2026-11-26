import cv2, sys
img = cv2.imread(sys.argv[1])
d = cv2.QRCodeDetector()
for scale in (1, 2, 3):
    im = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    for g in (im, cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)):
        val, pts, _ = d.detectAndDecode(g)
        if val:
            print(repr(val)); sys.exit()
try:
    a = cv2.QRCodeDetectorAruco()
    val, pts, _ = a.detectAndDecode(img); print("aruco", repr(val))
except Exception as e: print(e)
try:
    w = cv2.wechat_qrcode_WeChatQRCode(); print(w.detectAndDecode(img)[0])
except Exception as e: print(e)
