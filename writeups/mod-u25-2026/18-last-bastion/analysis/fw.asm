40: lsls r1, r7, #5
42: movs r0, r0
44: lsls r1, r7, #5
46: movs r0, r0
48: lsls r1, r7, #5
4a: movs r0, r0
4c: lsls r1, r7, #5
4e: movs r0, r0
50: lsls r1, r7, #5
52: movs r0, r0
54: lsls r1, r7, #5
56: movs r0, r0
58: lsls r1, r7, #5
5a: movs r0, r0
5c: lsls r1, r7, #5
5e: movs r0, r0
60: lsls r1, r7, #5
62: movs r0, r0
64: lsls r1, r7, #5
66: movs r0, r0
68: lsls r1, r7, #5
6a: movs r0, r0
6c: lsls r1, r7, #5
6e: movs r0, r0
70: lsls r1, r7, #5
72: movs r0, r0
74: lsls r1, r7, #5
76: movs r0, r0
78: lsls r1, r7, #5
7a: movs r0, r0
7c: lsls r1, r7, #5
7e: movs r0, r0
80: lsls r1, r7, #5
82: movs r0, r0
84: lsls r1, r7, #5
86: movs r0, r0
88: lsls r1, r7, #5
8a: movs r0, r0
8c: lsls r1, r7, #5
8e: movs r0, r0
90: lsls r1, r7, #5
92: movs r0, r0
94: lsls r1, r7, #5
96: movs r0, r0
98: lsls r1, r7, #5
9a: movs r0, r0
9c: lsls r1, r7, #5
9e: movs r0, r0
a0: lsls r1, r7, #5
a2: movs r0, r0
a4: lsls r1, r7, #5
a6: movs r0, r0
a8: lsls r1, r7, #5
aa: movs r0, r0
ac: lsls r1, r7, #5
ae: movs r0, r0
b0: lsls r1, r7, #5
b2: movs r0, r0
b4: lsls r1, r7, #5
b6: movs r0, r0
b8: lsls r1, r7, #5
ba: movs r0, r0
bc: lsls r1, r7, #5
be: movs r0, r0
c0: movs r0, r0
c2: movs r0, r0
c4: movs r0, r0
c6: movs r0, r0
c8: movs r0, r0
ca: movs r0, r0
cc: movs r0, r0
ce: movs r0, r0
d0: movs r0, r0
d2: movs r0, r0
d4: movs r0, r0
d6: movs r0, r0
d8: movs r0, r0
da: movs r0, r0
dc: movs r0, r0
de: movs r0, r0
e0: movs r0, r0
e2: movs r0, r0
e4: movs r0, r0
e6: movs r0, r0
e8: movs r0, r0
ea: movs r0, r0
ec: movs r0, r0
ee: movs r0, r0
f0: movs r0, r0
f2: movs r0, r0
f4: movs r0, r0
f6: movs r0, r0
f8: movs r0, r0
fa: movs r0, r0
fc: movs r0, r0
fe: movs r0, r0
100: push {r0, r1, r2, lr}
102: ldr r3, [pc, #0x34]
104: ldr r3, [r3]
106: str r3, [sp, #4]
108: mov.w r3, #0
10c: ldr r3, [pc, #0x2c]
10e: ldr r0, [r3]
110: eor.w r0, r0, r0, lsl #13
114: eor.w r0, r0, r0, lsr #17
118: eor.w r0, r0, r0, lsl #5
11c: str r0, [r3]
11e: ldr r3, [pc, #0x18]
120: ldr r2, [r3]
122: ldr r3, [sp, #4]
124: eors r2, r3
126: mov.w r3, #0
12a: beq #0x130
12c: bl #0x7f8
130: add sp, #0xc
132: ldr pc, [sp], #4
136: nop 
138: movs r0, r2
13a: movs r0, #0
13c: movs r0, r0
13e: movs r0, #0
140: ldr r3, [pc, #0x30]
142: ldr r3, [r3]
144: str r3, [sp, #4]
146: mov.w r3, #0
14a: tst.w lr, #4
14e: ite eq
150: mrseq r0, msp
154: mrsne r0, psp
158: push {lr}
15a: bl #0x1f4
15e: pop {pc}
160: ldr r3, [pc, #0x10]
162: ldr r2, [r3]
164: ldr r3, [sp, #4]
166: eors r2, r3
168: mov.w r3, #0
16c: beq #0x172
16e: bl #0x7f8
172: nop 
174: movs r0, r2
176: movs r0, #0
178: push {r0, r1, r2, lr}
17a: ldr r3, [pc, #0x28]
17c: movs r2, #3
17e: ldr r3, [r3]
180: str r3, [sp, #4]
182: mov.w r3, #0
186: mov.w r3, #0x40004000
18a: str r2, [r3, #0xc]
18c: ldr r3, [pc, #0x14]
18e: ldr r2, [r3]
190: ldr r3, [sp, #4]
192: eors r2, r3
194: mov.w r3, #0
198: beq #0x19e
19a: bl #0x7f8
19e: add sp, #0xc
1a0: ldr pc, [sp], #4
1a4: movs r0, r2
1a6: movs r0, #0
1a8: cmp r2, #0xa
1aa: cmp r2, #0x2a
1ac: orrs r0, r4
1ae: strb r0, [r2, r5]
1b0: mov r0, r4
1b2: strb r1, [r0, r5]
1b4: strb r4, [r1, r1]
1b6: cmp r5, #0x20
1b8: strh r0, [r4, r0]
1ba: strh r5, [r0, r5]
1bc: strb r5, [r0, r1]
1be: ldr r1, [pc, #0x150]
1c0: bxns sb
1c2: cmp r2, #0x20
1c4: cmp r2, #0x2a
1c6: movs r2, r1
1c8: push {r0, r1, r2, lr}
1ca: ldr r3, [pc, #0x1c]
1cc: ldr r0, [pc, #0x1c]
1ce: ldr r3, [r3]
1d0: str r3, [sp, #4]
1d2: mov.w r3, #0
1d6: bl #0x58c
1da: mov.w r3, #-0x1fff2000
1de: ldr r2, [pc, #0x10]
1e0: str.w r2, [r3, #0xd0c]
1e4: b #0x1e4
1e6: nop 
1e8: movs r0, r2
1ea: movs r0, #0
1ec: lsls r0, r5, #6
1ee: movs r0, r0
1f0: movs r4, r0
1f2: lsls r2, r7, #0x17
1f4: push {r0, r1, r4, lr}
1f6: ldr r3, [pc, #0x60]
1f8: mov r4, r0
1fa: ldr r3, [r3]
1fc: str r3, [sp, #4]
1fe: mov.w r3, #0
202: ldrd r2, r3, [r0]
206: cmp r2, #1
208: beq #0x21c
20a: cmp r2, #2
20c: beq #0x234
20e: cbnz r2, #0x24c
210: mov.w r3, #-0x1fff2000
214: ldr r2, [pc, #0x44]
216: str.w r2, [r3, #0xd0c]
21a: b #0x21a
21c: bl #0x100
220: ldr r3, [pc, #0x34]
222: str r0, [r4]
224: ldr r2, [r3]
226: ldr r3, [sp, #4]
228: eors r2, r3
22a: mov.w r3, #0
22e: beq #0x252
230: bl #0x7f8
234: cmp r3, #0xff
236: bhi #0x24c
238: cmp r3, #0x1f
23a: bls #0x244
23c: ldr r2, [pc, #0x20]
23e: ldr r2, [r2]
240: cmp r2, #2
242: bls #0x24c
244: ldr r2, [pc, #0x1c]
246: ldrb r3, [r2, r3]
248: uxtb r0, r3
24a: b #0x220
24c: mov.w r0, #-1
250: b #0x220
252: add sp, #8
254: pop {r4, pc}
256: nop 
258: movs r0, r2
25a: movs r0, #0
25c: movs r4, r0
25e: lsls r2, r7, #0x17
260: movs r4, r0
262: movs r0, #0
264: movs r0, r0
266: movs r0, #8
268: subs r5, #0xa
26a: subs r5, #0x3d
26c: str r0, [r4, r0]
26e: cmp r5, #0x52
270: adds r1, #0x32
272: adds r0, #0x30
274: add r0, r4
276: str r1, [r5, #0x74]
278: strb r1, [r5, #0x11]
27a: ldr r1, [r4, #0x44]
27c: str r0, [r4, r0]
27e: ldr r2, [r6, #0x74]
280: str r4, [r6, #0x54]
282: strb r3, [r4, #0x11]
284: ldr r1, [r5, #0x74]
286: movs r0, #0x6e
288: str r2, [r2, #0x54]
28a: str r4, [r5, #0x14]
28c: movs r0, #0x79
28e: subs r5, #0x3d
290: lsrs r5, r7, #8
292: movs r0, #0
294: movs r0, #0x20
296: ldr r5, [pc, #0x80]
298: ldr r1, [r4, #0x14]
29a: strb r6, [r5, #0x11]
29c: ldr r5, [r4, #0x64]
29e: ldr r1, [r4, #0x64]
2a0: str r3, [r4, #0x54]
2a2: orrs r0, r4
2a4: ldr r7, [r5, #0x64]
2a6: ldr r3, [r6, #0x74]
2a8: str r4, [r5, #0x54]
2aa: movs r0, #0x20
2ac: mov r0, r5
2ae: adds r2, #0x57
2b0: adds r1, #0x2e
2b2: lsrs r1, r5, #8
2b4: strb r0, [r0, #0x10]
2b6: strb r1, [r7, #1]
2b8: movs r0, #0x65
2ba: ldr r7, [r4]
2bc: ldr r5, [r4, #0x44]
2be: movs r7, #0x70
2c0: str r0, [r4, #0x60]
2c2: strb r7, [r5, #9]
2c4: str r0, [r4, #0x30]
2c6: ldr r7, [r5, #0x54]
2c8: str r5, [r5, #0x14]
2ca: str r6, [r5, #0x44]
2cc: lsrs r3, r6, #9
2ce: movs r0, r0
2d0: push {r0, r1, r2, lr}
2d2: ldr r3, [pc, #0x128]
2d4: movs r2, #0x10
2d6: ldr r3, [r3]
2d8: str r3, [sp, #4]
2da: mov.w r3, #0
2de: mov.w r3, #0x40004000
2e2: str r2, [r3, #0x10]
2e4: movs r2, #0xb
2e6: str r2, [r3, #8]
2e8: mov.w r3, #-0x1fff2000
2ec: movw r2, #0xffff
2f0: str.w r2, [r3, #0x100]
2f4: ldr r3, [pc, #0x108]
2f6: ldr r2, [r3]
2f8: cmp r2, #0
2fa: beq #0x3e4
2fc: ldr r3, [r3]
2fe: ldr r2, [pc, #0x104]
300: str r3, [r2]
302: bl #0x100
306: ldr r3, [pc, #0xf4]
308: ldr r2, [pc, #0xfc]
30a: str r0, [r3]
30c: movs r3, #0
30e: mov r1, r3
310: strb r1, [r2, r3]
312: adds r3, #1
314: cmp.w r3, #0x100
318: bne #0x310
31a: ldr r3, [pc, #0xf0]
31c: ldr r1, [pc, #0xf0]
31e: ldr r0, [r3]
320: movs r3, #0
322: cmp r3, r0
324: bne #0x3e8
326: movs r3, #0
328: ldr r1, [pc, #0xe8]
32a: ldrb r0, [r1], #1
32e: strb r0, [r2, r3]
330: adds r3, #1
332: cmp r3, #0x15
334: bne #0x32a
336: mov.w r3, #-0x1fff2000
33a: movs r4, #0
33c: ldr r2, [pc, #0xd8]
33e: str.w r4, [r3, #0xd98]
342: str.w r4, [r3, #0xd9c]
346: str.w r2, [r3, #0xda0]
34a: movs r2, #1
34c: str.w r2, [r3, #0xd98]
350: mov.w r2, #0x20000000
354: str.w r2, [r3, #0xd9c]
358: ldr r2, [pc, #0xc0]
35a: str.w r2, [r3, #0xda0]
35e: movs r2, #2
360: str.w r2, [r3, #0xd98]
364: mov.w r2, #0x40000000
368: str.w r2, [r3, #0xd9c]
36c: ldr r2, [pc, #0xb0]
36e: str.w r2, [r3, #0xda0]
372: movs r2, #3
374: str.w r2, [r3, #0xd98]
378: ldr r2, [pc, #0xa8]
37a: str.w r2, [r3, #0xd9c]
37e: ldr r2, [pc, #0xa8]
380: str.w r2, [r3, #0xda0]
384: movs r2, #4
386: str.w r2, [r3, #0xd98]
38a: ldr r2, [pc, #0xa0]
38c: str.w r2, [r3, #0xd9c]
390: ldr r2, [pc, #0x9c]
392: str.w r2, [r3, #0xda0]
396: ldr.w r2, [r3, #0xd24]
39a: orr r2, r2, #0x70000
39e: str.w r2, [r3, #0xd24]
3a2: movs r2, #5
3a4: str.w r2, [r3, #0xd94]
3a8: dsb sy
3ac: isb sy
3b0: ldr r5, [pc, #0x80]
3b2: str r4, [r5]
3b4: bl #0x100
3b8: strd r0, r4, [r5, #4]
3bc: ldr r0, [pc, #0x78]
3be: bl #0x58c
3c2: ldr r0, [pc, #0x78]
3c4: bl #0x58c
3c8: ldr r0, [pc, #0x74]
3ca: bl #0x58c
3ce: ldr r0, [pc, #0x78]
3d0: msr psp, r0
3d4: movs r0, #3
3d6: msr control, r0
3da: isb sy
3de: bl #0xfb4
3e2: b #0x3e2
3e4: ldr r3, [pc, #0x5c]
3e6: b #0x2fe
3e8: cmp r3, #0x20
3ea: beq #0x326
3ec: ldrb r5, [r1], #1
3f0: add.w r4, r3, #0x20
3f4: strb r5, [r2, r4]
3f6: adds r3, #1
3f8: b #0x322
3fa: nop 
3fc: movs r0, r2
3fe: movs r0, #0
400: asrs r0, r0, #0x18
402: movs r0, r0
404: movs r0, r0
406: movs r0, #0
408: movs r0, r0
40a: movs r0, #8
40c: asrs r0, r0, #0x14
40e: movs r0, r0
410: asrs r4, r0, #0x14
412: movs r0, r0
414: lsls r0, r3, #0x12
416: movs r0, r0
418: movs r5, r5
41a: lsls r0, r0, #0xc
41c: movs r7, r4
41e: asrs r0, r0, #0xc
420: movs r1, r7
422: asrs r0, r0, #0xc
424: movs r0, r0
426: movs r0, #8
428: movs r1, r3
42a: asrs r0, r0, #4
42c: asrs r0, r0, #0x14
42e: movs r0, r0
430: movs r7, r1
432: asrs r0, r0, #4
434: movs r4, r0
436: movs r0, #0
438: lsls r0, r5, #9
43a: movs r0, r0
43c: lsls r3, r2, #0xa
43e: movs r0, r0
440: lsls r5, r6, #0xa
442: movs r0, r0
444: cmp r7, ip
446: lsls r3, r4, #4
448: cdp2 p0, #0, c2, c0, c0, #0
44c: push {r0, r1, r2, lr}
44e: ldr r3, [pc, #0x30]
450: ldr r2, [pc, #0x30]
452: ldr r3, [r3]
454: str r3, [sp, #4]
456: mov.w r3, #0
45a: ldr r1, [pc, #0x2c]
45c: ldr r3, [pc, #0x2c]
45e: cmp r3, r1
460: blo #0x470
462: movs r1, #0
464: ldr r3, [pc, #0x28]
466: ldr r2, [pc, #0x2c]
468: cmp r3, r2
46a: blo #0x47a
46c: bl #0x2d0
470: ldr r0, [r2], #4
474: str r0, [r3], #4
478: b #0x45e
47a: str r1, [r3], #4
47e: b #0x468
480: movs r0, r2
482: movs r0, #0
484: asrs r0, r0, #0x18
486: movs r0, r0
488: movs r0, r0
48a: movs r0, #0
48c: movs r0, r0
48e: movs r0, #0
490: movs r0, r0
492: movs r0, #0
494: lsls r4, r6, #0x11
496: movs r0, #0
498: strh r0, [r2, r1]
49a: adds r2, #0x2d
49c: adds r0, #0x31
49e: movs r0, #0x30
4a0: ldrsb r6, [r0, r5]
4a2: cmp r6, #0x32
4a4: movs r0, #0x31
4a6: muls r7, r1, r7
4a8: adds r0, #0x35
4aa: adds r5, #0x2f
4ac: movs r1, r6
4ae: movs r0, r0
4b0: push {r0, r1, r4, lr}
4b2: ldr r3, [pc, #0x30]
4b4: add r2, r1
4b6: ldr r3, [r3]
4b8: str r3, [sp, #4]
4ba: mov.w r3, #0
4be: subs r3, r0, #1
4c0: cmp r1, r2
4c2: bne #0x4d6
4c4: ldr r3, [pc, #0x1c]
4c6: ldr r2, [r3]
4c8: ldr r3, [sp, #4]
4ca: eors r2, r3
4cc: mov.w r3, #0
4d0: beq #0x4e0
4d2: bl #0x7f8
4d6: ldrb r4, [r1], #1
4da: strb r4, [r3, #1]!
4de: b #0x4c0
4e0: add sp, #8
4e2: pop {r4, pc}
4e4: movs r0, r2
4e6: movs r0, #0
4e8: push {r0, r1, r4, lr}
4ea: ldr r3, [pc, #0x2c]
4ec: add r2, r0
4ee: ldr r3, [r3]
4f0: str r3, [sp, #4]
4f2: mov.w r3, #0
4f6: mov r3, r0
4f8: cmp r3, r2
4fa: bne #0x50e
4fc: ldr r3, [pc, #0x18]
4fe: ldr r2, [r3]
500: ldr r3, [sp, #4]
502: eors r2, r3
504: mov.w r3, #0
508: beq #0x514
50a: bl #0x7f8
50e: strb r1, [r3], #1
512: b #0x4f8
514: add sp, #8
516: pop {r4, pc}
518: movs r0, r2
51a: movs r0, #0
51c: push {r0, r1, r2, lr}
51e: ldr r3, [pc, #0x2c]
520: ldr r3, [r3]
522: str r3, [sp, #4]
524: mov.w r3, #0
528: mov.w r3, #0x40004000
52c: ldr r2, [r3, #4]
52e: lsls r2, r2, #0x1f
530: bmi #0x52c
532: str r0, [r3]
534: ldr r3, [pc, #0x14]
536: ldr r2, [r3]
538: ldr r3, [sp, #4]
53a: eors r2, r3
53c: mov.w r3, #0
540: beq #0x546
542: bl #0x7f8
546: add sp, #0xc
548: ldr pc, [sp], #4
54c: movs r0, r2
54e: movs r0, #0
550: push {r0, r1, r2, lr}
552: ldr r3, [pc, #0x34]
554: ldr r3, [r3]
556: str r3, [sp, #4]
558: mov.w r3, #0
55c: mov.w r3, #0x40004000
560: ldr r2, [r3, #4]
562: lsls r2, r2, #0x1e
564: bpl #0x57c
566: ldr r0, [r3]
568: ldr r3, [pc, #0x1c]
56a: uxtb r0, r0
56c: ldr r2, [r3]
56e: ldr r3, [sp, #4]
570: eors r2, r3
572: mov.w r3, #0
576: beq #0x580
578: bl #0x7f8
57c: wfi 
57e: b #0x560
580: add sp, #0xc
582: ldr pc, [sp], #4
586: nop 
588: movs r0, r2
58a: movs r0, #0
58c: push {r0, r1, r4, lr}
58e: ldr r3, [pc, #0x38]
590: subs r4, r0, #1
592: ldr r3, [r3]
594: str r3, [sp, #4]
596: mov.w r3, #0
59a: ldrb r3, [r4, #1]!
59e: cbnz r3, #0x5b2
5a0: ldr r3, [pc, #0x24]
5a2: ldr r2, [r3]
5a4: ldr r3, [sp, #4]
5a6: eors r2, r3
5a8: mov.w r3, #0
5ac: beq #0x5c4
5ae: bl #0x7f8
5b2: cmp r3, #0xa
5b4: bne #0x5bc
5b6: movs r0, #0xd
5b8: bl #0x51c
5bc: ldrb r0, [r4]
5be: bl #0x51c
5c2: b #0x59a
5c4: add sp, #8
5c6: pop {r4, pc}
5c8: movs r0, r2
5ca: movs r0, #0
5cc: push {r0, r1, r2, r4, r5, lr}
5ce: ldr r3, [pc, #0x38]
5d0: ldr r5, [pc, #0x38]
5d2: ldr r3, [r3]
5d4: str r3, [sp, #4]
5d6: mov.w r3, #0
5da: lsrs r3, r0, #4
5dc: mov r4, r0
5de: ldrb r0, [r5, r3]
5e0: bl #0x51c
5e4: ldr r3, [pc, #0x20]
5e6: ldr r2, [r3]
5e8: ldr r3, [sp, #4]
5ea: eors r2, r3
5ec: mov.w r3, #0
5f0: beq #0x5f6
5f2: bl #0x7f8
5f6: and r4, r4, #0xf
5fa: ldrb r0, [r5, r4]
5fc: add sp, #0xc
5fe: pop.w {r4, r5, lr}
602: b.w #0x51c
606: nop 
608: movs r0, r2
60a: movs r0, #0
60c: lsrs r0, r4, #0x20
60e: movs r0, r0
610: adds r1, #0x30
612: adds r3, #0x32
614: adds r5, #0x34
616: adds r7, #0x36
618: subs r1, #0x38
61a: str r1, [r4, #0x24]
61c: str r3, [r4, #0x44]
61e: str r5, [r4, #0x64]
620: movs r0, r0
622: movs r0, r0
624: push {r0, r1, r4, r5, r6, lr}
626: ldr r3, [pc, #0x38]
628: mov r5, r0
62a: ldr r3, [r3]
62c: str r3, [sp, #4]
62e: mov.w r3, #0
632: movs r4, #0x1c
634: ldr r6, [pc, #0x2c]
636: lsr.w r3, r5, r4
63a: and r3, r3, #0xf
63e: ldrb r0, [r6, r3]
640: subs r4, #4
642: bl #0x51c
646: adds r3, r4, #4
648: bne #0x636
64a: ldr r3, [pc, #0x14]
64c: ldr r2, [r3]
64e: ldr r3, [sp, #4]
650: eors r2, r3
652: mov.w r3, #0
656: beq #0x65c
658: bl #0x7f8
65c: add sp, #8
65e: pop {r4, r5, r6, pc}
660: movs r0, r2
662: movs r0, #0
664: lsls r0, r2, #0x18
666: movs r0, r0
668: push {r0, r1, r2, r4, r5, lr}
66a: ldr r3, [pc, #0x30]
66c: mov r4, r0
66e: ldr r3, [r3]
670: str r3, [sp, #4]
672: mov.w r3, #0
676: adds r5, r0, r1
678: cmp r4, r5
67a: bne #0x68e
67c: ldr r3, [pc, #0x1c]
67e: ldr r2, [r3]
680: ldr r3, [sp, #4]
682: eors r2, r3
684: mov.w r3, #0
688: beq #0x698
68a: bl #0x7f8
68e: ldrb r0, [r4], #1
692: bl #0x5cc
696: b #0x678
698: add sp, #0xc
69a: pop {r4, r5, pc}
69c: movs r0, r2
69e: movs r0, #0
6a0: push {r0, r1, r2, r3, r4, r5, r6, lr}
6a2: ldr r3, [pc, #0x68]
6a4: ldr r3, [r3]
6a6: str r3, [sp, #0xc]
6a8: mov.w r3, #0
6ac: cbnz r0, #0x6cc
6ae: ldr r3, [pc, #0x5c]
6b0: ldr r2, [r3]
6b2: ldr r3, [sp, #0xc]
6b4: eors r2, r3
6b6: mov.w r3, #0
6ba: beq #0x6c0
6bc: bl #0x7f8
6c0: movs r0, #0x30
6c2: add sp, #0x10
6c4: pop.w {r4, r5, r6, lr}
6c8: b.w #0x51c
6cc: mov r3, sp
6ce: movs r4, #0
6d0: mov r6, r3
6d2: movs r5, #0xa
6d4: udiv r1, r0, r5
6d8: mls r2, r5, r1, r0
6dc: adds r2, #0x30
6de: strb r2, [r3], #1
6e2: mov r2, r0
6e4: cmp r2, #9
6e6: mov r0, r1
6e8: add.w r4, r4, #1
6ec: bhi #0x6d4
6ee: subs r4, #1
6f0: bhs #0x704
6f2: ldr r3, [pc, #0x18]
6f4: ldr r2, [r3]
6f6: ldr r3, [sp, #0xc]
6f8: eors r2, r3
6fa: mov.w r3, #0
6fe: bne #0x6bc
700: add sp, #0x10
702: pop {r4, r5, r6, pc}
704: ldrb r0, [r6, r4]
706: bl #0x51c
70a: b #0x6ee
70c: movs r0, r2
70e: movs r0, #0
710: push {r0, r1, r4, r5, r6, lr}
712: movs r6, #0xa
714: udiv r5, r0, r6
718: ldr r3, [pc, #0x38]
71a: mov r4, r0
71c: mov r0, r5
71e: ldr r3, [r3]
720: str r3, [sp, #4]
722: mov.w r3, #0
726: bl #0x6a0
72a: movs r0, #0x2e
72c: bl #0x51c
730: ldr r3, [pc, #0x20]
732: ldr r2, [r3]
734: ldr r3, [sp, #4]
736: eors r2, r3
738: mov.w r3, #0
73c: beq #0x742
73e: bl #0x7f8
742: mls r0, r6, r5, r4
746: adds r0, #0x30
748: uxtb r0, r0
74a: add sp, #8
74c: pop.w {r4, r5, r6, lr}
750: b.w #0x51c
754: movs r0, r2
756: movs r0, #0
758: push {r0, r1, r4, r5, r6, lr}
75a: ldr r3, [pc, #0x44]
75c: mov r5, r0
75e: ldr r3, [r3]
760: str r3, [sp, #4]
762: mov.w r3, #0
766: movs r4, #0
768: subs r6, r1, #1
76a: bl #0x550
76e: cmp r0, #0xd
770: add.w r3, r5, r4
774: beq #0x76a
776: cmp r0, #0xa
778: beq #0x784
77a: cmp r6, r4
77c: ble #0x76a
77e: adds r4, #1
780: strb r0, [r3]
782: b #0x76a
784: movs r2, #0
786: strb r2, [r3]
788: ldr r3, [pc, #0x14]
78a: ldr r2, [r3]
78c: ldr r3, [sp, #4]
78e: eors r2, r3
790: mov.w r3, #0
794: beq #0x79a
796: bl #0x7f8
79a: mov r0, r4
79c: add sp, #8
79e: pop {r4, r5, r6, pc}
7a0: movs r0, r2
7a2: movs r0, #0
7a4: push {r0, r1, r4, lr}
7a6: ldr r3, [pc, #0x20]
7a8: ldr r3, [r3]
7aa: str r3, [sp, #4]
7ac: mov.w r3, #0
7b0: svc #0
7b2: ldr r3, [pc, #0x14]
7b4: ldr r2, [r3]
7b6: ldr r3, [sp, #4]
7b8: eors r2, r3
7ba: mov.w r3, #0
7be: beq #0x7c4
7c0: bl #0x7f8
7c4: add sp, #8
7c6: pop {r4, pc}
7c8: movs r0, r2
7ca: movs r0, #0
7cc: cmp r2, #0xa
7ce: cmp r2, #0x2a
7d0: strh r0, [r4, r4]
7d2: adcs r4, r2
7d4: ldr r3, [pc, #0x10c]
7d6: ldr r1, [pc, #0x80]
7d8: strb r6, [r1, r1]
7da: bxns r8
7dc: ldr r1, [pc, #0x148]
7de: ldr r4, [r2, r5]
7e0: mov r0, r4
7e2: strb r1, [r0, r5]
7e4: strb r4, [r1, r1]
7e6: cmp r5, #0x20
7e8: strh r0, [r4, r0]
7ea: strh r5, [r0, r5]
7ec: strb r5, [r0, r1]
7ee: ldr r1, [pc, #0x150]
7f0: bxns sb
7f2: cmp r2, #0x20
7f4: cmp r2, #0x2a
7f6: movs r2, r1
7f8: push {r0, r1, r2, lr}
7fa: ldr r3, [pc, #0x1c]
7fc: ldr r0, [pc, #0x1c]
7fe: ldr r3, [r3]
800: str r3, [sp, #4]
802: mov.w r3, #0
806: bl #0x58c
80a: movs r3, #0
80c: movs r1, #1
80e: mov r2, r3
810: mov r0, r3
812: bl #0x7a4
816: b #0x816
818: movs r0, r2
81a: movs r0, #0
81c: lsls r4, r1, #0x1f
81e: movs r0, r0
820: adds r1, #0x30
822: adds r3, #0x32
824: adds r5, #0x34
826: adds r7, #0x36
828: subs r1, #0x38
82a: str r1, [r4, #0x24]
82c: str r3, [r4, #0x44]
82e: str r5, [r4, #0x64]
830: movs r0, r0
832: movs r0, r0
834: push {r0, r1, r2, r4, r5, r6, r7, lr}
836: ldr r3, [pc, #0x5c]
838: ldr r6, [pc, #0x5c]
83a: ldr r3, [r3]
83c: str r3, [sp, #4]
83e: mov.w r3, #0
842: ldr r3, [pc, #0x58]
844: subs r2, #1
846: add.w r1, r3, r1, lsl #7
84a: ldrb r3, [r2, #1]!
84e: cbnz r3, #0x862
850: ldr r3, [pc, #0x40]
852: ldr r2, [r3]
854: ldr r3, [sp, #4]
856: eors r2, r3
858: mov.w r3, #0
85c: beq #0x88e
85e: bl #0x7f8
862: sub.w r4, r3, #0x20
866: uxtb r4, r4
868: cmp r4, #0x40
86a: it hs
86c: movhs r3, #0x20
86e: movs r4, #0
870: subs r3, #0x20
872: add.w r3, r3, r3, lsl #2
876: add r3, r6
878: adds r5, r4, r0
87a: cmp r5, #0x7f
87c: ittt le
87e: ldrble r7, [r3, r4]
880: addle r5, r1, r0
882: strble r7, [r5, r4]
884: adds r4, #1
886: cmp r4, #5
888: bne #0x878
88a: adds r0, #6
88c: b #0x84a
88e: add sp, #0xc
890: pop {r4, r5, r6, r7, pc}
892: nop 
894: movs r0, r2
896: movs r0, #0
898: asrs r4, r3, #0xb
89a: movs r0, r0
89c: lsls r4, r6, #1
89e: movs r0, #0
8a0: push {r0, r1, r2, lr}
8a2: ldr r3, [pc, #0x40]
8a4: subs r0, #1
8a6: ldr r3, [r3]
8a8: str r3, [sp, #4]
8aa: mov.w r3, #0
8ae: subs r1, #1
8b0: ldrb r3, [r0, #1]!
8b4: ldrb r2, [r1, #1]!
8b8: cbz r3, #0x8bc
8ba: cbnz r2, #0x8d4
8bc: subs r3, r3, r2
8be: rsbs r0, r3, #0
8c0: adcs r0, r3
8c2: ldr r3, [pc, #0x20]
8c4: ldr r2, [r3]
8c6: ldr r3, [sp, #4]
8c8: eors r2, r3
8ca: mov.w r3, #0
8ce: beq #0x8dc
8d0: bl #0x7f8
8d4: cmp r3, r2
8d6: beq #0x8b0
8d8: movs r0, #0
8da: b #0x8c2
8dc: add sp, #0xc
8de: ldr pc, [sp], #4
8e2: nop 
8e4: movs r0, r2
8e6: movs r0, #0
8e8: push {r0, r1, r2, lr}
8ea: ldr r3, [pc, #0x40]
8ec: ldr r3, [r3]
8ee: str r3, [sp, #4]
8f0: mov.w r3, #0
8f4: mov r3, r0
8f6: mov r0, r3
8f8: ldrb r2, [r3], #1
8fc: cbz r2, #0x914
8fe: cmp r2, #0x20
900: bne #0x8f6
902: mov r3, r0
904: movs r2, #0
906: strb r2, [r3], #1
90a: mov r0, r3
90c: ldrb r2, [r0]
90e: adds r3, #1
910: cmp r2, #0x20
912: beq #0x90a
914: ldr r3, [pc, #0x14]
916: ldr r2, [r3]
918: ldr r3, [sp, #4]
91a: eors r2, r3
91c: mov.w r3, #0
920: beq #0x926
922: bl #0x7f8
926: add sp, #0xc
928: ldr pc, [sp], #4
92c: movs r0, r2
92e: movs r0, #0
930: push.w {r0, r1, r4, r5, r6, r7, r8, lr}
934: mov r4, r3
936: ldr r3, [pc, #0x60]
938: mov r8, r0
93a: ldr r3, [r3]
93c: str r3, [sp, #4]
93e: mov.w r3, #0
942: movs r3, #0
944: mov r7, r1
946: mov r6, r2
948: mov r1, r3
94a: mov r2, r3
94c: movs r0, #1
94e: ldr r5, [sp, #0x20]
950: bl #0x7a4
954: and r3, r0, #0xf
958: adds r3, #0x62
95a: str.w r3, [r8]
95e: ubfx r3, r0, #4, #4
962: adds r3, #0x60
964: str r3, [r7]
966: ubfx r3, r0, #8, #4
96a: adds r3, #0x63
96c: str r3, [r6]
96e: ubfx r3, r0, #0xc, #2
972: adds r3, #0x41
974: ubfx r0, r0, #0xe, #2
978: str r3, [r4]
97a: addw r0, r0, #0x1f3
97e: ldr r3, [pc, #0x18]
980: str r0, [r5]
982: ldr r2, [r3]
984: ldr r3, [sp, #4]
986: eors r2, r3
988: mov.w r3, #0
98c: beq #0x992
98e: bl #0x7f8
992: add sp, #8
994: pop.w {r4, r5, r6, r7, r8, pc}
998: movs r0, r2
99a: movs r0, #0
99c: str r3, [r4, #0x64]
99e: movs r0, #0x67
9a0: strb r5, [r6, #1]
9a2: str r4, [r4, #0x14]
9a4: str r4, [r6, #0x54]
9a6: lsrs r4, r4, #9
9a8: movs r0, r0
9aa: movs r0, r0
9ac: push {r4, r5, lr}
9ae: mov r4, r0
9b0: mov r5, r1
9b2: sub sp, #0x2c
9b4: ldr r3, [pc, #0x40]
9b6: movs r2, #0x20
9b8: ldr r1, [pc, #0x40]
9ba: add r0, sp, #4
9bc: ldr r3, [r3]
9be: str r3, [sp, #0x24]
9c0: mov.w r3, #0
9c4: bl #0x4b0
9c8: mov r2, r5
9ca: mov r1, r4
9cc: add r0, sp, #4
9ce: bl #0x4b0
9d2: movs r2, #0x20
9d4: add r1, sp, #4
9d6: ldr r0, [pc, #0x24]
9d8: bl #0x4b0
9dc: ldr r0, [pc, #0x20]
9de: bl #0x58c
9e2: ldr r3, [pc, #0x14]
9e4: ldr r2, [r3]
9e6: ldr r3, [sp, #0x24]
9e8: eors r2, r3
9ea: mov.w r3, #0
9ee: beq #0x9f4
9f0: bl #0x7f8
9f4: add sp, #0x2c
9f6: pop {r4, r5, pc}
9f8: movs r0, r2
9fa: movs r0, #0
9fc: movs r4, r2
9fe: movs r0, #0
a00: lsrs r4, r3, #6
a02: movs r0, r0
a04: ldr r2, [r2, r1]
a06: lsls r3, r3, #1
a08: subs r2, #0x5d
a0a: movs r0, r4
a0c: push {r4, r5, r6, lr}
a0e: mov r5, r0
a10: sub sp, #0x48
a12: ldr r3, [pc, #0x54]
a14: movs r2, #0x40
a16: ldr r1, [pc, #0x54]
a18: add r0, sp, #4
a1a: ldr r3, [r3]
a1c: str r3, [sp, #0x44]
a1e: mov.w r3, #0
a22: bl #0x4b0
a26: ldr r0, [pc, #0x48]
a28: bl #0x58c
a2c: mov r0, r5
a2e: bl #0x6a0
a32: ldr r0, [pc, #0x40]
a34: bl #0x58c
a38: movs r6, #0
a3a: add r4, sp, #4
a3c: cmp r6, r5
a3e: blt #0xa58
a40: ldr r0, [pc, #0x34]
a42: bl #0x58c
a46: ldr r3, [pc, #0x20]
a48: ldr r2, [r3]
a4a: ldr r3, [sp, #0x44]
a4c: eors r2, r3
a4e: mov.w r3, #0
a52: beq #0xa64
a54: bl #0x7f8
a58: ldrb r0, [r4], #1
a5c: bl #0x5cc
a60: adds r6, #1
a62: b #0xa3c
a64: add sp, #0x48
a66: pop {r4, r5, r6, pc}
a68: movs r0, r2
a6a: movs r0, #0
a6c: movs r4, r6
a6e: movs r0, #0
a70: lsrs r4, r0, #8
a72: movs r0, r0
a74: lsrs r0, r1, #8
a76: movs r0, r0
a78: lsrs r1, r6, #0x1e
a7a: movs r0, r0
a7c: push {r0, r1, r2, lr}
a7e: ldr r2, [pc, #0x48]
a80: mov r3, r0
a82: subs r0, #0x30
a84: ldr r2, [r2]
a86: str r2, [sp, #4]
a88: mov.w r2, #0
a8c: uxtb r2, r0
a8e: cmp r2, #9
a90: bls #0xa9e
a92: sub.w r2, r3, #0x61
a96: cmp r2, #5
a98: bhi #0xab0
a9a: sub.w r0, r3, #0x57
a9e: ldr r3, [pc, #0x28]
aa0: ldr r2, [r3]
aa2: ldr r3, [sp, #4]
aa4: eors r2, r3
aa6: mov.w r3, #0
aaa: beq #0xac2
aac: bl #0x7f8
ab0: sub.w r2, r3, #0x41
ab4: cmp r2, #5
ab6: ite hi
ab8: movhi.w r0, #-1
abc: subls.w r0, r3, #0x37
ac0: b #0xa9e
ac2: add sp, #0xc
ac4: ldr pc, [sp], #4
ac8: movs r0, r2
aca: movs r0, #0
acc: push.w {r0, r1, r2, r4, r5, r6, r7, r8, sb, lr}
ad0: ldr r3, [pc, #0x60]
ad2: mov r6, r1
ad4: ldr r3, [r3]
ad6: str r3, [sp, #4]
ad8: mov.w r3, #0
adc: mov r4, r1
ade: adds r5, r0, #2
ae0: add.w r8, r1, r2
ae4: ldrb r0, [r5, #-0x2]
ae8: cbz r0, #0xb08
aea: ldrb sb, [r5, #-0x1]
aee: cmp.w sb, #0
af2: beq #0xb08
af4: cmp r4, r8
af6: beq #0xb08
af8: bl #0xa7c
afc: mov r7, r0
afe: mov r0, sb
b00: bl #0xa7c
b04: cmp r7, #0
b06: bge #0xb1c
b08: ldr r3, [pc, #0x28]
b0a: subs r0, r4, r6
b0c: ldr r2, [r3]
b0e: ldr r3, [sp, #4]
b10: eors r2, r3
b12: mov.w r3, #0
b16: beq #0xb2e
b18: bl #0x7f8
b1c: cmp r0, #0
b1e: add.w r5, r5, #2
b22: blt #0xb08
b24: orr.w r0, r0, r7, lsl #4
b28: strb r0, [r4], #1
b2c: b #0xae4
b2e: add sp, #0xc
b30: pop.w {r4, r5, r6, r7, r8, sb, pc}
b34: movs r0, r2
b36: movs r0, #0
b38: lsls r1, r0, #1
b3a: movs r0, r0
b3c: push {r0, r1, r2, r3, r4, lr}
b3e: mov r2, r0
b40: ldr r3, [pc, #0x6c]
b42: mov r0, r1
b44: ldr r3, [r3]
b46: str r3, [sp, #0xc]
b48: mov.w r3, #0
b4c: cbz r2, #0xb82
b4e: movs r3, #0
b50: ldrb.w r1, [sp]
b54: strb.w r1, [sp]
b58: movs r1, #0xa
b5a: cbnz r2, #0xb88
b5c: mov r2, r3
b5e: subs r1, r0, #1
b60: subs r2, #1
b62: bhs #0xb9c
b64: ldr r1, [pc, #0x4c]
b66: add r3, r0
b68: ldrb r2, [r1], #1
b6c: cbnz r2, #0xba6
b6e: strb r2, [r3]
b70: ldr r3, [pc, #0x3c]
b72: ldr r2, [r3]
b74: ldr r3, [sp, #0xc]
b76: eors r2, r3
b78: mov.w r3, #0
b7c: beq #0xbac
b7e: bl #0x7f8
b82: movs r1, #0x30
b84: movs r3, #1
b86: b #0xb54
b88: udiv r4, r2, r1
b8c: mls r2, r1, r4, r2
b90: adds r2, #0x30
b92: strb.w r2, [sp, r3]
b96: mov r2, r4
b98: adds r3, #1
b9a: b #0xb5a
b9c: ldrb.w r4, [sp, r2]
ba0: strb r4, [r1, #1]!
ba4: b #0xb60
ba6: strb r2, [r3], #1
baa: b #0xb68
bac: add sp, #0x10
bae: pop {r4, pc}
bb0: movs r0, r2
bb2: movs r0, #0
bb4: lsrs r0, r7, #0xc
bb6: movs r0, r0
bb8: strh r0, [r2, r1]
bba: adds r2, #0x2d
bbc: adds r0, #0x31
bbe: movs r0, #0x30
bc0: strh r0, [r2, r1]
bc2: strb r7, [r1, r1]
bc4: strh r0, [r4, r0]
bc6: ldr r4, [pc, #0x114]
bc8: ldr r1, [r0, r5]
bca: tst r0, r0
bcc: ldr r3, [pc, #0x148]
bce: subs r2, #0x52
bd0: orrs r0, r4
bd2: ldr r7, [pc, #0x130]
bd4: cmp r3, sl
bd6: lsls r4, r0, #1
bd8: cmp r3, sl
bda: strb r4, [r2, r1]
bdc: ldr r6, [pc, #0x124]
bde: strh r7, [r0, r5]
be0: movs r0, #0x3a
be2: ldr r7, [pc, #0x130]
be4: ldr r3, [pc, #0x10c]
be6: add r5, r8
be8: movs r0, r0
bea: movs r0, r0
bec: push {lr}
bee: ldr r3, [pc, #0x94]
bf0: sub sp, #0x3c
bf2: ldr r3, [r3]
bf4: str r3, [sp, #0x34]
bf6: mov.w r3, #0
bfa: add r3, sp, #0x18
bfc: str r3, [sp]
bfe: add r2, sp, #0x10
c00: add r3, sp, #0x14
c02: add r1, sp, #0xc
c04: add r0, sp, #8
c06: bl #0x930
c0a: mov.w r2, #0x400
c0e: movs r1, #0
c10: ldr r0, [pc, #0x74]
c12: bl #0x4e8
c16: movs r1, #0
c18: ldr r2, [pc, #0x70]
c1a: mov r0, r1
c1c: bl #0x834
c20: add r1, sp, #0x1c
c22: ldr r0, [sp, #8]
c24: bl #0xb3c
c28: movs r1, #2
c2a: mov r2, r0
c2c: movs r0, #0
c2e: bl #0x834
c32: add r1, sp, #0x1c
c34: ldr r0, [sp, #0xc]
c36: bl #0xb3c
c3a: movs r1, #2
c3c: mov r2, r0
c3e: movs r0, #0x36
c40: bl #0x834
c44: add r1, sp, #0x1c
c46: ldr r0, [sp, #0x10]
c48: bl #0xb3c
c4c: movs r1, #3
c4e: mov r2, r0
c50: movs r0, #0
c52: bl #0x834
c56: ldr r2, [pc, #0x38]
c58: movs r1, #5
c5a: movs r0, #0
c5c: bl #0x834
c60: ldr r3, [pc, #0x20]
c62: ldr r2, [r3]
c64: ldr r3, [sp, #0x34]
c66: eors r2, r3
c68: mov.w r3, #0
c6c: beq #0xc72
c6e: bl #0x7f8
c72: movs r1, #6
c74: movs r0, #0
c76: ldr r2, [pc, #0x1c]
c78: add sp, #0x3c
c7a: ldr lr, [sp], #4
c7e: b.w #0x834
c82: nop 
c84: movs r0, r2
c86: movs r0, #0
c88: lsls r4, r6, #1
c8a: movs r0, #0
c8c: lsrs r0, r7, #0xe
c8e: movs r0, r0
c90: lsrs r3, r1, #0xf
c92: movs r0, r0
c94: lsrs r0, r3, #0xf
c96: movs r0, r0
c98: str r5, [r5, #0x14]
c9a: ldr r1, [r5, #0x64]
c9c: subs r6, #0x74
c9e: movs r0, r4
ca0: str r0, [r5, #0x54]
ca2: strb r4, [r5, #1]
ca4: str r0, [r0, #0x30]
ca6: ldr r7, [r5, #0x54]
ca8: str r5, [r5, #0x14]
caa: str r6, [r5, #0x44]
cac: subs r2, #0x73
cae: movs r2, r1
cb0: movs r0, #0x20
cb2: str r0, [r5, #0x54]
cb4: strb r4, [r5, #1]
cb6: movs r0, #0x20
cb8: movs r0, #0x20
cba: movs r0, #0x20
cbc: movs r0, #0x20
cbe: movs r0, #0x20
cc0: movs r0, #0x20
cc2: movs r0, #0x20
cc4: movs r0, #0x20
cc6: strb r0, [r4, #0x10]
cc8: ldr r0, [r5, #0x14]
cca: movs r0, #0x73
ccc: str r0, [r5, #0x54]
cce: strb r4, [r5, #1]
cd0: movs r2, r1
cd2: movs r0, #0x20
cd4: str r5, [r5, #0x54]
cd6: str r4, [r6, #0x54]
cd8: movs r0, #0x72
cda: movs r0, #0x20
cdc: movs r0, #0x20
cde: movs r0, #0x20
ce0: movs r0, #0x20
ce2: movs r0, #0x20
ce4: movs r0, #0x20
ce6: movs r0, #0x20
ce8: strb r0, [r4, #0xc]
cea: ldr r0, [r5, #0x74]
cec: movs r0, #0x77
cee: str r5, [r5, #0x54]
cf0: strb r1, [r4, #0xd]
cf2: strb r5, [r6, #9]
cf4: ldr r5, [r4, #0x54]
cf6: ldr r5, [r4, #0x64]
cf8: strb r4, [r6, #0xd]
cfa: movs r2, r1
cfc: movs r0, #0x20
cfe: ldr r1, [r5, #0x64]
d00: ldr r6, [r4, #0x74]
d02: movs r0, #0x20
d04: movs r0, #0x20
d06: movs r0, #0x20
d08: movs r0, #0x20
d0a: movs r0, #0x20
d0c: movs r0, #0x20
d0e: movs r0, #0x20
d10: movs r0, #0x20
d12: ldr r0, [r4, #0x50]
d14: str r7, [r5, #0x44]
d16: ldr r5, [r4, #0x44]
d18: cmp r7, #0x20
d1a: str r0, [r4, #0x60]
d1c: strb r1, [r5, #9]
d1e: strb r5, [r5, #0x1d]
d20: strb r1, [r4, #9]
d22: lsrs r5, r4, #9
d24: movs r0, #0
d26: strb r0, [r4, #0xc]
d28: strb r3, [r4, #9]
d2a: str r5, [r4, #0x54]
d2c: movs r0, #0x6e
d2e: movs r0, #0x20
d30: movs r0, #0x20
d32: movs r0, #0x20
d34: movs r0, #0x20
d36: movs r0, #0x20
d38: movs r0, #0x20
d3a: movs r0, #0x20
d3c: str r2, [r6, #0x54]
d3e: ldr r5, [r5, #0x74]
d40: str r4, [r6, #0x54]
d42: ldr r0, [pc, #0x80]
d44: ldr r1, [pc, #0x134]
d46: ldr r0, [r4, #0x50]
d48: strb r1, [r5, #9]
d4a: ldr r2, [r6, #0x74]
d4c: subs r2, #0x72
d4e: str r0, [r4, #0x40]
d50: ldr r5, [r6, #0x54]
d52: movs r0, #0x70
d54: strb r6, [r4, #9]
d56: ldr r7, [r5, #0x64]
d58: movs r0, #0x74
d5a: str r0, [r6, #0x14]
d5c: str r6, [r5, #0x54]
d5e: movs r0, #0x6c
d60: ldr r0, [r5]
d62: ldrb r5, [r4, #1]
d64: lsrs r1, r5, #8
d66: movs r0, #0
d68: str r0, [r4, #0x40]
d6a: str r1, [r5, #0x14]
d6c: movs r0, #0x67
d6e: ldr r4, [r7, #0x60]
d70: movs r0, #0x3e
d72: ldr r4, [r7]
d74: ldrb r5, [r4, #1]
d76: movs r0, #0x3e
d78: movs r0, #0x20
d7a: movs r0, #0x20
d7c: movs r0, #0x20
d7e: ldr r3, [r4, #0x74]
d80: ldr r5, [r5, #0x54]
d82: str r0, [r4, #0x40]
d84: str r1, [r5, #0x14]
d86: ldr r7, [r4, #0x64]
d88: strb r7, [r5, #0xd]
d8a: ldr r4, [r6, #0x14]
d8c: subs r2, #0x63
d8e: str r0, [r4, #0x50]
d90: ldr r3, [r4, #4]
d92: movs r0, #0x6f
d94: movs r0, #0x6e
d96: ldrb r2, [r4, #5]
d98: str r4, [r6, #0x54]
d9a: movs r0, #0x73
d9c: str r7, [r5, #0x64]
d9e: strh r0, [r4, r0]
da0: movs r0, #0x58
da2: strb r2, [r4, #0x15]
da4: str r6, [r4, #0x64]
da6: strb r5, [r4, #9]
da8: ldr r0, [r4, #0x10]
daa: movs r0, #0x6e
dac: str r0, [r5, #0x54]
dae: lsrs r0, r7, #9
db0: movs r0, #0
db2: ldr r0, [r4, #0x40]
db4: str r7, [r5, #0x74]
db6: ldr r1, [r5, #0x64]
db8: ldrh r0, [r4, r4]
dba: str r2, [r6, #0x54]
dbc: strb r3, [r6, #1]
dbe: ldr r0, [r7]
dc0: ldrb r5, [r4, #1]
dc2: movs r0, #0x5d
dc4: movs r0, #0x20
dc6: movs r0, #0x20
dc8: str r5, [r5, #0x14]
dca: ldr r1, [r5, #0x64]
dcc: str r4, [r6, #0x54]
dce: str r6, [r5, #0x14]
dd0: str r6, [r5, #0x34]
dd2: movs r0, #0x65
dd4: ldr r4, [r5, #0x74]
dd6: ldr r7, [r4, #0x14]
dd8: movs r0, #0x6e
dda: str r0, [r5, #0x30]
ddc: str r0, [r5, #0x14]
dde: ldr r4, [r5, #0x44]
de0: ldr r5, [r4, #0x64]
de2: str r7, [r4, #0x54]
de4: strb r5, [r5, #8]
de6: strb r5, [r4, #0xd]
de8: ldr r0, [r6, #0x74]
dea: strb r6, [r5, #0xd]
dec: cmp r1, #0x65
dee: movs r2, r1
df0: movs r0, #0x20
df2: strb r3, [r6, #0x11]
df4: strb r1, [r4, #0x11]
df6: strb r5, [r6, #0xd]
df8: movs r0, #0x20
dfa: movs r0, #0x20
dfc: movs r0, #0x20
dfe: movs r0, #0x20
e00: movs r0, #0x20
e02: movs r0, #0x20
e04: movs r0, #0x20
e06: strb r0, [r4, #0xc]
e08: strb r5, [r4, #0xd]
e0a: ldr r3, [r6, #0x14]
e0c: ldr r7, [r5, #0x64]
e0e: ldr r0, [r4, #0x40]
e10: strb r5, [r4, #0x19]
e12: ldr r5, [r4, #0x44]
e14: movs r2, r1
e16: movs r0, #0x20
e18: str r3, [r6, #0x54]
e1a: str r4, [r6, #0x34]
e1c: str r6, [r4, #0x74]
e1e: subs r4, #0x20
e20: str r0, [r5, #0x54]
e22: subs r6, #0x78
e24: movs r0, #0x20
e26: movs r0, #0x20
e28: movs r0, #0x20
e2a: movs r0, #0x20
e2c: strb r0, [r4, #0x1c]
e2e: ldr r2, [r6, #0x14]
e30: str r4, [r6, #0x54]
e32: str r0, [r4, #0x30]
e34: ldr r7, [r5, #0x64]
e36: ldr r6, [r4, #0x14]
e38: movs r0, #0x67
e3a: ldr r2, [r4, #0x44]
e3c: str r7, [r5, #0x34]
e3e: movs r0, #0x6b
e40: ldr r0, [r5, #0x50]
e42: ldr r1, [r4, #0x14]
e44: strb r6, [r5, #0x11]
e46: ldr r5, [r4, #0x64]
e48: ldr r1, [r4, #0x64]
e4a: str r3, [r4, #0x54]
e4c: lsrs r1, r5, #8
e4e: movs r0, #0
e50: strb r0, [r4, #0xc]
e52: strb r5, [r4, #0x11]
e54: ldr r4, [r6, #0x14]
e56: str r6, [r5, #0x74]
e58: subs r4, #0x20
e5a: str r1, [r5, #0x44]
e5c: adds r2, #0x78
e5e: str r0, [r5, #0x54]
e60: subs r6, #0x78
e62: movs r0, #0x20
e64: movs r0, #0x20
e66: str r2, [r6, #0x54]
e68: str r1, [r4, #0x44]
e6a: strb r0, [r4]
e6c: ldr r2, [r6, #0x74]
e6e: str r4, [r6, #0x54]
e70: strb r3, [r4, #0x11]
e72: str r5, [r4, #0x44]
e74: strb r0, [r4, #0xc]
e76: strb r5, [r4, #0x11]
e78: ldr r4, [r6, #0x14]
e7a: str r6, [r5, #0x74]
e7c: str r0, [r4, #0x20]
e7e: strb r1, [r7, #0x11]
e80: lsrs r5, r4, #9
e82: ldr r0, [r0, #0x50]
e84: strb r5, [r4, #0x11]
e86: strb r5, [r4, #9]
e88: ldr r1, [pc, #0]
e8a: subs r5, #0x61
e8c: asrs r0, r0
e8e: movs r0, #0x20
e90: str r1, [r1, #0x24]
e92: movs r5, r7
e94: movs r0, #0x41
e96: ldr r1, [pc, #0x80]
e98: subs r5, #0x63
e9a: asrs r0, r0
e9c: movs r0, #0x20
e9e: str r6, [r2, #0x14]
ea0: subs r5, #0x62
ea2: ldr r0, [r0, #0x30]
ea4: movs r0, #0x56
ea6: str r0, [r4, #0x60]
ea8: movs r5, r7
eaa: ldrb r0, [r1, #9]
eac: movs r0, #0x20
eae: strh r2, [r0, r1]
eb0: strh r3, [r1, r1]
eb2: orrs r5, r7
eb4: ldr r7, [pc, #0x130]
eb6: cmp r3, sl
eb8: lsrs r4, r0, #9
eba: ldr r0, [r0, #0x10]
ebc: str r6, [r5, #0x64]
ebe: lsls r7, r5, #1
ec0: ldr r5, [r5, #0x74]
ec2: str r4, [r4, #0x54]
ec4: subs r2, #0x6c
ec6: movs r0, r4
ec8: str r3, [r6, #0x34]
eca: str r2, [r6, #0x54]
ecc: ldr r5, [r4, #0x64]
ece: ldr r4, [pc, #0]
ed0: add r3, r8
ed2: movs r2, r7
ed4: ldr r4, [r4, #0x14]
ed6: str r1, [r4, #0x74]
ed8: ldr r0, [r0, #0x40]
eda: str r7, [r5, #0x74]
edc: ldr r1, [r5, #0x64]
ede: str r0, [r0, #0x30]
ee0: str r0, [r5, #0x14]
ee2: ldr r4, [r5, #0x44]
ee4: ldr r5, [r4, #0x64]
ee6: str r7, [r4, #0x54]
ee8: movs r0, #0x3a
eea: str r0, [r0, #0x20]
eec: str r1, [r4, #0x44]
eee: strb r0, [r4, #8]
ef0: strb r5, [r4, #0xd]
ef2: ldr r0, [r6, #0x74]
ef4: strb r6, [r5, #0xd]
ef6: lsrs r5, r4, #9
ef8: ldr r0, [r0, #0x50]
efa: ldr r1, [r4, #0x14]
efc: strb r6, [r5, #0x11]
efe: ldr r5, [r4, #0x64]
f00: ldr r1, [r4, #0x64]
f02: str r3, [r4, #0x54]
f04: ldr r0, [r4, #0x50]
f06: str r7, [r5, #0x44]
f08: movs r0, #0x65
f0a: strb r7, [r4, #9]
f0c: ldr r1, [r4, #0x64]
f0e: str r4, [r6, #0x54]
f10: lsrs r4, r4, #9
f12: str r0, [r0, #0x10]
f14: strb r5, [r6, #0x11]
f16: movs r0, #0x68
f18: str r6, [r4, #0x14]
f1a: ldr r1, [r5, #0x44]
f1c: movs r2, r1
f1e: strb r3, [r6, #0x11]
f20: strb r1, [r4, #0x11]
f22: strb r5, [r6, #0xd]
f24: ldr r0, [r0, #0x40]
f26: strb r5, [r4, #0x19]
f28: ldr r5, [r4, #0x44]
f2a: movs r0, #0x3a
f2c: strb r0, [r0, #0xc]
f2e: strb r5, [r4, #0x11]
f30: str r3, [r4, #0x64]
f32: lsls r7, r4, #1
f34: str r4, [r4, #0x54]
f36: ldr r6, [r5, #0x14]
f38: str r5, [r4, #0x44]
f3a: cmp r0, #0x20
f3c: ldr r4, [r5, #0x74]
f3e: ldr r7, [r4, #0x14]
f40: movs r0, #0x6e
f42: ldr r6, [r4, #0x14]
f44: strb r2, [r6, #0xd]
f46: cmp r1, #0x74
f48: movs r2, r1
f4a: str r2, [r4, #0x14]
f4c: movs r0, #0x64
f4e: str r0, [r5, #0x54]
f50: lsrs r0, r7, #9
f52: strb r0, [r0, #0xc]
f54: strb r5, [r4, #0x11]
f56: ldr r4, [r6, #0x14]
f58: str r6, [r5, #0x74]
f5a: strb r0, [r0, #0x14]
f5c: str r3, [r6, #0x14]
f5e: str r7, [r4, #0x54]
f60: movs r0, #0x3a
f62: str r3, [r6, #0x54]
f64: strb r4, [r6, #0x11]
f66: ldr r1, [r5, #0x64]
f68: movs r0, #0x67
f6a: ldr r4, [r7, #0x10]
f6c: ldrb r4, [r4, #1]
f6e: ldr r2, [r6]
f70: ldrb r5, [r4, #1]
f72: lsrs r6, r7, #8
f74: str r0, [r0, #0x40]
f76: ldr r5, [r4, #0x64]
f78: str r1, [r5, #0x54]
f7a: movs r0, #0x64
f7c: strb r7, [r5, #9]
f7e: ldr r0, [r4, #0x70]
f80: strb r5, [r6, #0x11]
f82: ldr r0, [r4, #0x70]
f84: movs r0, #0x66
f86: str r2, [r6, #0x14]
f88: str r6, [r5, #0x74]
f8a: lsrs r5, r4, #9
f8c: strb r0, [r0, #0x18]
f8e: ldr r1, [r4, #0x44]
f90: str r5, [r6, #0x54]
f92: movs r0, #0x3a
f94: strb r0, [r0, #0x14]
f96: ldr r6, [r5, #0x34]
f98: ldr r6, [r5, #0x74]
f9a: ldr r7, [r6, #0x64]
f9c: str r0, [r4, #0x30]
f9e: ldr r7, [r5, #0x54]
fa0: str r5, [r5, #0x14]
fa2: str r6, [r5, #0x44]
fa4: cmp r0, #0x20
fa6: strb r4, [r6, #9]
fa8: movs r0, #0x79
faa: ldr r7, [r4]
fac: ldr r5, [r4, #0x44]
fae: movs r7, #0x70
fb0: lsrs r1, r5, #8
fb2: movs r0, r0
fb4: push.w {r4, r5, r6, r7, r8, lr}
fb8: ldr r3, [pc, #0x264]
fba: sub.w sp, sp, #0x320
fbe: movs r2, #0x20
fc0: movs r1, #0
fc2: ldr r0, [pc, #0x260]
fc4: ldr r3, [r3]
fc6: str r3, [sp, #0x31c]
fc8: mov.w r3, #0
fcc: bl #0x4e8
fd0: bl #0xbec
fd4: ldr r7, [pc, #0x250]
fd6: ldr r4, [pc, #0x254]
fd8: mov r0, r7
fda: bl #0x58c
fde: mov.w r1, #0x200
fe2: add r0, sp, #0x11c
fe4: bl #0x758
fe8: ldr r3, [r4, #8]
fea: add r0, sp, #0x11c
fec: adds r3, #1
fee: str r3, [r4, #8]
ff0: bl #0x8e8
ff4: ldr r1, [pc, #0x238]
ff6: mov r5, r0
ff8: add r0, sp, #0x11c
ffa: bl #0x8a0
ffe: cmp r0, #0
1000: bne #0xfd8
1002: ldr r1, [pc, #0x230]
1004: add r0, sp, #0x11c
1006: bl #0x8a0
100a: cbz r0, #0x104a
100c: ldr r0, [pc, #0x228]
100e: bl #0x58c
1012: ldr r0, [pc, #0x228]
1014: bl #0x58c
1018: ldr r0, [pc, #0x224]
101a: bl #0x58c
101e: ldr r0, [pc, #0x224]
1020: bl #0x58c
1024: ldr r0, [pc, #0x220]
1026: bl #0x58c
102a: ldr r0, [pc, #0x220]
102c: bl #0x58c
1030: ldr r0, [pc, #0x21c]
1032: bl #0x58c
1036: ldr r0, [pc, #0x21c]
1038: bl #0x58c
103c: ldr r0, [pc, #0x218]
103e: bl #0x58c
1042: ldr r0, [pc, #0x218]
1044: bl #0x58c
1048: b #0xfd8
104a: ldr r1, [pc, #0x214]
104c: add r0, sp, #0x11c
104e: bl #0x8a0
1052: mov r6, r0
1054: cbz r0, #0x10a6
1056: add r5, sp, #0x18
1058: add r3, sp, #0x14
105a: add r2, sp, #0x10
105c: add r1, sp, #0xc
105e: add r0, sp, #8
1060: str r5, [sp]
1062: bl #0x930
1066: ldr r0, [pc, #0x1fc]
1068: bl #0x58c
106c: ldr r0, [sp, #8]
106e: bl #0x6a0
1072: ldr r0, [pc, #0x1f4]
1074: bl #0x58c
1078: ldr r0, [sp, #0xc]
107a: bl #0x6a0
107e: ldr r0, [pc, #0x1ec]
1080: bl #0x58c
1084: ldr r0, [sp, #0x10]
1086: bl #0x6a0
108a: ldr r0, [pc, #0x1e4]
108c: bl #0x58c
1090: ldr r0, [sp, #0x14]
1092: bl #0x710
1096: ldr r0, [pc, #0x1dc]
1098: bl #0x58c
109c: ldr r0, [sp, #0x18]
109e: bl #0x710
10a2: ldr r0, [pc, #0x1d4]
10a4: b #0x1044
10a6: ldr r1, [pc, #0x1d4]
10a8: add r0, sp, #0x11c
10aa: bl #0x8a0
10ae: cbz r0, #0x10e4
10b0: add r5, sp, #0x1c
10b2: mov r8, r5
10b4: movs r3, #0
10b6: mov r1, r6
10b8: mov r2, r3
10ba: movs r0, #2
10bc: bl #0x7a4
10c0: adds r2, r0, #1
10c2: beq #0x10ce
10c4: adds r6, #1
10c6: cmp r6, #0x20
10c8: strb r0, [r5], #1
10cc: bne #0x10b4
10ce: movs r3, #0
10d0: ldr r0, [pc, #0x1ac]
10d2: strb.w r3, [r8, r6]
10d6: bl #0x58c
10da: mov r0, r8
10dc: bl #0x58c
10e0: ldr r0, [pc, #0x1a0]
10e2: b #0x1044
10e4: ldr r1, [pc, #0x1a0]
10e6: add r0, sp, #0x11c
10e8: bl #0x8a0
10ec: mov r6, r0
10ee: cbz r0, #0x1106
10f0: bl #0xbec
10f4: ldr r0, [pc, #0x194]
10f6: bl #0x58c
10fa: mov.w r1, #0x400
10fe: ldr r0, [pc, #0x190]
1100: bl #0x668
1104: b #0x10e0
1106: ldr r1, [pc, #0x18c]
1108: add r0, sp, #0x11c
110a: bl #0x8a0
110e: cbz r0, #0x1142
1110: movs r0, #0xa
1112: subs r2, r5, #1
1114: ldrb r3, [r2, #1]!
1118: subs r3, #0x30
111a: uxtb r1, r3
111c: cmp r1, #9
111e: bls #0x113c
1120: mov r0, r5
1122: bl #0x8e8
1126: movs r2, #0x40
1128: ldr r1, [pc, #0x16c]
112a: bl #0xacc
112e: cmp r6, #0x80
1130: mov r0, r6
1132: it ge
1134: movge r0, #0x80
1136: bl #0xa0c
113a: b #0xfd8
113c: mla r6, r0, r6, r3
1140: b #0x1114
1142: ldr r1, [pc, #0x158]
1144: add r0, sp, #0x11c
1146: bl #0x8a0
114a: cbz r0, #0x1198
114c: ldrb r3, [r5]
114e: cbnz r3, #0x115e
1150: ldr r0, [pc, #0x14c]
1152: bl #0x58c
1156: ldr r0, [r4, #4]
1158: bl #0x624
115c: b #0x10e0
115e: movs r2, #4
1160: mov r0, r5
1162: add r1, sp, #0x1c
1164: bl #0xacc
1168: cmp r0, #4
116a: beq #0x1170
116c: ldr r0, [pc, #0x134]
116e: b #0x1044
1170: ldr r2, [sp, #0x1c]
1172: ldr r1, [r4, #4]
1174: ldr r3, [pc, #0x130]
1176: rev r2, r2
1178: eors r3, r1
117a: cmp r2, r3
117c: bne #0x1186
117e: movs r3, #1
1180: ldr r0, [pc, #0x128]
1182: str r3, [r4]
1184: b #0x1044
1186: movs r3, #0
1188: movs r0, #1
118a: mov r2, r3
118c: mov r1, r3
118e: bl #0x7a4
1192: str r0, [r4, #4]
1194: ldr r0, [pc, #0x118]
1196: b #0x1044
1198: ldr r1, [pc, #0x118]
119a: add r0, sp, #0x11c
119c: bl #0x8a0
11a0: cbz r0, #0x11ac
11a2: ldr r0, [pc, #0x114]
11a4: bl #0x58c
11a8: ldr r0, [r4]
11aa: b #0x1158
11ac: ldr r1, [pc, #0x10c]
11ae: add r0, sp, #0x11c
11b0: bl #0x8a0
11b4: cbz r0, #0x11da
11b6: ldr r3, [r4]
11b8: cbnz r3, #0x11be
11ba: ldr r0, [pc, #0x104]
11bc: b #0x1044
11be: add r1, sp, #0x1c
11c0: mov.w r2, #0x100
11c4: mov r0, r5
11c6: bl #0xacc
11ca: subs r1, r0, #0
11cc: bgt #0x11d2
11ce: ldr r0, [pc, #0xf4]
11d0: b #0x1044
11d2: add r0, sp, #0x1c
11d4: bl #0x9ac
11d8: b #0xfd8
11da: ldr r1, [pc, #0xec]
11dc: add r0, sp, #0x11c
11de: bl #0x8a0
11e2: cbz r0, #0x121c
11e4: movs r2, #1
11e6: mov r0, r5
11e8: add r1, sp, #0x1c
11ea: bl #0xacc
11ee: cmp r0, #1
11f0: beq #0x11f6
11f2: ldr r0, [pc, #0xd8]
11f4: b #0x1044
11f6: movs r3, #0
11f8: movs r0, #2
11fa: mov r2, r3
11fc: ldrb.w r1, [sp, #0x1c]
1200: bl #0x7a4
1204: adds r3, r0, #1
1206: mov r5, r0
1208: bne #0x120e
120a: ldr r0, [pc, #0xc4]
120c: b #0x1044
120e: ldr r0, [pc, #0xc4]
1210: bl #0x58c
1214: uxtb r0, r5
1216: bl #0x5cc
121a: b #0x10e0
121c: ldr r0, [pc, #0xb8]
121e: b #0x1044
1220: movs r0, r2
1222: movs r0, #0
1224: movs r4, r2
1226: movs r0, #0
1228: lsrs r0, r3, #0x12
122a: movs r0, r0
122c: movs r4, r0
122e: movs r0, #0
1230: lsrs r2, r6, #0x1e
1232: movs r0, r0
1234: lsrs r0, r4, #0x12
1236: movs r0, r0
1238: lsrs r5, r4, #0x12
123a: movs r0, r0
123c: lsrs r0, r6, #0x12
123e: movs r0, r0
1240: lsrs r2, r2, #0x13
1242: movs r0, r0
1244: lsrs r4, r7, #0x13
1246: movs r0, r0
1248: lsrs r5, r4, #0x14
124a: movs r0, r0
124c: lsrs r7, r4, #0x15
124e: movs r0, r0
1250: lsrs r1, r6, #0x16
1252: movs r0, r0
1254: lsrs r0, r6, #0x17
1256: movs r0, r0
1258: lsrs r6, r2, #0x18
125a: movs r0, r0
125c: lsrs r7, r1, #0x19
125e: movs r0, r0
1260: lsrs r3, r0, #0x1a
1262: movs r0, r0
1264: lsrs r1, r1, #0x1a
1266: movs r0, r0
1268: lsrs r5, r1, #0x1a
126a: movs r0, r0
126c: lsrs r4, r2, #0x1a
126e: movs r0, r0
1270: lsrs r3, r3, #0x1a
1272: movs r0, r0
1274: lsrs r3, r4, #0x1a
1276: movs r0, r0
1278: lsrs r2, r5, #0x1a
127a: movs r0, r0
127c: lsrs r3, r7, #0x1a
127e: movs r0, r0
1280: lsrs r0, r0, #0x1b
1282: movs r0, r0
1284: lsrs r1, r6, #0x1e
1286: movs r0, r0
1288: lsrs r0, r1, #0x1b
128a: movs r0, r0
128c: lsrs r7, r1, #0x1b
128e: movs r0, r0
1290: lsls r4, r6, #1
1292: movs r0, #0
1294: lsrs r4, r2, #0x1b
1296: movs r0, r0
1298: movs r4, r6
129a: movs r0, #0
129c: lsrs r1, r3, #0x1b
129e: movs r0, r0
12a0: lsrs r7, r3, #0x1b
12a2: movs r0, r0
12a4: lsrs r3, r5, #0x1b
12a6: movs r0, r0
12a8: ldrb r5, [r1, #0x12]
12aa: ldrh r3, [r5, r1]
12ac: lsrs r1, r7, #0x1b
12ae: movs r0, r0
12b0: lsrs r3, r2, #0x1c
12b2: movs r0, r0
12b4: lsrs r6, r3, #0x1c
12b6: movs r0, r0
12b8: lsrs r5, r4, #0x1c
12ba: movs r0, r0
12bc: lsrs r5, r5, #0x1c
12be: movs r0, r0
12c0: lsrs r4, r6, #0x1c
12c2: movs r0, r0
12c4: lsrs r2, r1, #0x1d
12c6: movs r0, r0
12c8: lsrs r3, r2, #0x1d
12ca: movs r0, r0
12cc: lsrs r3, r3, #0x1d
12ce: movs r0, r0
12d0: lsrs r5, r6, #0x1d
12d2: movs r0, r0
12d4: lsrs r5, r1, #0x1e
12d6: movs r0, r0
12d8: lsrs r5, r2, #0x1e
12da: movs r0, r0
12dc: movs r0, r0
12de: movs r0, r0
12e0: movs r0, r0
12e2: ldrsh r0, [r0, r4]
12e4: movs r0, r0
12e6: movs r0, r0
12e8: movs r0, r0
12ea: movs r0, r0
12ec: movs r0, r0
12ee: movs r0, r0
12f0: movs r0, r0
12f2: movs r0, r0
12f4: str r0, [r0, #0x30]
12f6: lsrs r3, r2, #0x20
12f8: str r4, [r4, #0x34]
12fa: movs r0, r0
12fc: movs r0, r0
12fe: movs r0, r0
1300: movs r0, r0
1302: movs r0, r0
1304: movs r0, r0
1306: movs r0, r0
1308: movs r0, r0
130a: movs r0, r0
130c: movs r0, r0
130e: movs r0, r0
1310: movs r0, r0
1312: movs r0, r0
1314: movs r0, r0
1316: movs r0, r0
1318: movs r0, r0
131a: movs r0, r0
131c: lsrs r0, r0, #0x20
131e: lsrs r0, r1, #0x20
1320: lsrs r0, r1, #0x20
1322: str r0, [r0]
1324: lsls r0, r4, #1
1326: str r0, [r0]
1328: lsrs r0, r2, #0x20
132a: lsls r4, r0, #0xc
132c: str r6, [r7, r4]
132e: cmp r1, sb
1330: movs r6, r7
1332: ldrb r2, [r0, #0x1d]
1334: lsls r0, r0, #1
1336: str r2, [r0, #0x14]
1338: ldr r1, [pc, #0x144]
133a: adcs r6, r0
133c: ldr r1, [pc, #0x124]
133e: adds r6, #0x49
1340: asrs r0, r3, #0x10
1342: ldrb r2, [r2, #0x1c]
1344: movs r7, #0x10
1346: cmp r5, r8
1348: subs r1, #0x45
134a: ldr r2, [pc, #0xf0]
134c: ldr r1, [pc, #0x124]
134e: lsls r0, r6, #4
1350: lsrs r1, r6, #5
1352: lsls r5, r0, #0xc
1354: ldr r1, [pc, #0xd8]
1356: ldr r1, [pc, #0x124]
1358: lsls r6, r6, #0x18
135a: ldr r1, [pc, #0x124]
135c: subs r1, r5, #0
135e: movs r0, r0
1360: movs r6, r6
1362: movs r0, r0
1364: movs r0, r0
1366: movs r0, r0
1368: movs r0, r0
136a: movs r0, r0
136c: asrs r0, r0, #0x10
136e: asrs r4, r2, #0x10
1370: asrs r4, r2, #0x10
1372: asrs r0, r0
1374: asrs r2, r4, #0x10
1376: movs r0, r1
1378: movs r0, r0
137a: movs r0, r0
137c: movs r0, r0
137e: movs r0, r0
1380: ldrb r0, [r0, #0x10]
1382: asrs r2, r2, #4
1384: ldrb r2, [r2, #0x10]
1386: ldr r1, [pc, #0x1fc]
1388: ldr r1, [pc, #0x124]
138a: subs r6, #0x36
138c: adcs r1, r0
138e: movs r2, #0x41
1390: adcs r7, r7
1392: movs r2, #0x41
1394: ldrb r4, [r3, #0x1c]
1396: ldr r1, [pc, #0x124]
1398: adcs r1, r1
139a: lsrs r7, r7, #5
139c: lsrs r1, r1, #4
139e: subs r6, #1
13a0: ldr r1, [pc, #0x104]
13a2: ldrb r1, [r1, #9]
13a4: lsrs r7, r7, #1
13a6: lsrs r0, r1, #0x20
13a8: lsls r7, r7, #1
13aa: ldrb r1, [r0, #0x1d]
13ac: lsls r1, r0, #1
13ae: ands r0, r4
13b0: subs r7, #0x41
13b2: ldrb r1, [r0, #0x1c]
13b4: asrs r0, r1, #0x10
13b6: asrs r2, r4
13b8: eors r7, r7
13ba: eors r0, r0
13bc: ldrb r0, [r0, #0x1d]
13be: lsrs r2, r0, #0x10
13c0: ldrb r2, [r0, #0x1c]
13c2: lsls r7, r7, #0x11
13c4: asrs r0, r1, #0x20
13c6: subs r6, #0x7f
13c8: adcs r1, r0
13ca: subs r6, #0x41
13cc: lsrs r7, r7, #5
13ce: lsrs r1, r1, #4
13d0: subs r6, #6
13d2: str r1, [r0, r5]
13d4: ldrsh r1, [r4, r0]
13d6: lsrs r7, r7, #5
13d8: cmp r1, #0x19
13da: mov r6, r8
13dc: ldr r1, [pc, #0x124]
13de: adds r1, #0x49
13e0: lsls r1, r0, #4
13e2: lsls r7, r7, #5
13e4: subs r7, #1
13e6: eors r0, r0
13e8: subs r7, #0x40
13ea: movs r0, #0x1f
13ec: movs r0, #0x40
13ee: subs r7, #0x1f
13f0: subs r0, #0x40
13f2: subs r7, #0x40
13f4: asrs r3, r4, #0x11
13f6: asrs r0, r1, #0x10
13f8: lsls r3, r4, #0xd
13fa: ldrb r4, [r0]
13fc: lsls r4, r0, #0xc
13fe: str r1, [r4, r5]
1400: cmp r1, sb
1402: lsls r3, r0, #1
1404: adcs r7, r7
1406: lsls r1, r0, #1
1408: movs r0, r0
140a: movs r0, r0
140c: movs r0, r0
140e: adcs r1, r0
1410: lsls r7, r7, #1
1412: movs r0, r0
1414: movs r0, r0
1416: movs r0, r0
1418: movs r0, r0
141a: movs r0, r0
141c: movs r0, r0
141e: movs r0, r0
1420: movs r0, r0
1422: movs r0, r0
1424: movs r0, r0
1426: movs r0, r0
1428: movs r0, r0
142a: movs r0, r0
142c: movs r0, r0
142e: movs r0, r0
1430: movs r0, r0
1432: movs r0, r0
1434: movs r0, r0
1436: movs r0, r0
1438: movs r0, r0
143a: movs r0, r0
143c: movs r0, r0
143e: movs r0, r0
1440: movs r0, r0
1442: movs r0, r0
1444: movs r0, r0
1446: movs r0, r0
1448: movs r0, r0
144a: movs r0, r0
144c: movs r0, r0
144e: movs r0, r0
1450: movs r0, r0
1452: movs r0, r0
1454: movs r0, r0
1456: movs r0, r0
1458: movs r0, r0
145a: movs r0, r0
145c: movs r0, r0
145e: movs r0, r0
1460: movs r0, r0
1462: movs r0, r0
1464: movs r0, r0
1466: movs r0, r0
1468: movs r0, r0
146a: movs r0, r0
146c: movs r0, r0
146e: movs r0, r0
1470: movs r0, r0
1472: movs r0, r0
1474: movs r0, r0
1476: movs r0, r0
1478: movs r0, r0
147a: movs r0, r0
147c: movs r0, r0
147e: movs r0, r0
1480: movs r0, r0
1482: movs r0, r0
1484: movs r0, r0
1486: movs r0, r0
1488: movs r0, r0
148a: movs r0, r0
148c: movs r0, r0
148e: movs r0, r0
1490: movs r0, r0
1492: movs r0, r0
1494: movs r0, r0
1496: movs r0, r0
1498: movs r0, r0
149a: movs r0, r0
149c: movs r0, r0
149e: movs r0, r0
14a0: movs r0, r0
14a2: movs r0, r0
14a4: movs r0, r0
14a6: movs r0, r0
14a8: movs r0, r0
14aa: movs r0, r0
14ac: movs r0, r0
14ae: movs r0, r0
14b0: movs r0, r0
14b2: movs r0, r0
14b4: movs r0, r0
14b6: movs r0, r0
14b8: movs r0, r0
14ba: movs r0, r0
14bc: movs r0, r0
14be: movs r0, r0
14c0: movs r0, r0
14c2: movs r0, r0
14c4: movs r0, r0
14c6: movs r0, r0
14c8: movs r0, r0
14ca: movs r0, r0
14cc: movs r0, r0
14ce: movs r0, r0
14d0: movs r0, r0
14d2: movs r0, r0
14d4: movs r0, r0
14d6: movs r0, r0
14d8: movs r0, r0
14da: movs r0, r0
14dc: movs r0, r0
14de: movs r0, r0
14e0: movs r0, r0
14e2: movs r0, r0
14e4: movs r0, r0
14e6: movs r0, r0
14e8: movs r0, r0
14ea: movs r0, r0
14ec: movs r0, r0
14ee: movs r0, r0
14f0: movs r0, r0
14f2: movs r0, r0
14f4: movs r0, r0
14f6: movs r0, r0
14f8: movs r0, r0
14fa: movs r0, r0
14fc: movs r0, r0
14fe: movs r0, r0
1500: movs r2, r3
1502: movs r0, r0
1504: ldr r4, [pc, #0x118]
1506: bx r8
1508: ldr r3, [r7, #0x44]
150a: str r7, [r5, #0x34]
150c: ldr r1, [r4, #0x44]
150e: strb r7, [r3, #1]
1510: str r2, [r6, #0x14]
1512: strb r3, [r4, #0x11]
1514: str r1, [r5, #0x34]
1516: ldrsh r5, [r4, r5]
1518: strb r4, [r4, #0x15]
151a: ldr r5, [r5, #0x54]
151c: ldrb r1, [r7, #0x15]
151e: movs r0, r0
1520: movs r0, r0
1522: movs r0, r0
1524: movs r0, r0
1526: movs r0, r0
1528: movs r0, r0
152a: movs r0, r0
152c: movs r0, r0
152e: movs r0, r0
1530: movs r0, r0
1532: movs r0, r0
1534: movs r0, r0
1536: movs r0, r0
1538: movs r0, r0
153a: movs r0, r0
153c: movs r0, r0
153e: movs r0, r0
1540: movs r0, r0
1542: movs r0, r0
1544: movs r0, r0
1546: movs r0, r0
1548: movs r0, r0
154a: movs r0, r0
154c: movs r0, r0
154e: movs r0, r0
1550: movs r0, r0
1552: movs r0, r0
1554: movs r0, r0
1556: movs r0, r0
1558: movs r0, r0
155a: movs r0, r0
155c: movs r0, r0
155e: movs r0, r0
1560: movs r0, r0
1562: movs r0, r0
1564: movs r0, r0
1566: movs r0, r0
1568: movs r0, r0
156a: movs r0, r0
156c: movs r0, r0
156e: movs r0, r0
1570: movs r0, r0
1572: movs r0, r0
1574: movs r0, r0
1576: movs r0, r0
1578: movs r0, r0
157a: movs r0, r0
157c: movs r0, r0
157e: movs r0, r0
1580: movs r0, r0
1582: movs r0, r0
1584: movs r0, r0
1586: movs r0, r0
1588: movs r0, r0
158a: movs r0, r0
158c: movs r0, r0
158e: movs r0, r0
1590: movs r0, r0
1592: movs r0, r0
1594: movs r0, r0
1596: movs r0, r0
1598: movs r0, r0
159a: movs r0, r0
159c: movs r0, r0
159e: movs r0, r0
15a0: movs r0, r0
15a2: movs r0, r0
15a4: movs r0, r0
15a6: movs r0, r0
15a8: movs r0, r0
15aa: movs r0, r0
15ac: movs r0, r0
15ae: movs r0, r0
15b0: movs r0, r0
15b2: movs r0, r0
15b4: movs r0, r0
15b6: movs r0, r0
15b8: movs r0, r0
15ba: movs r0, r0
15bc: movs r0, r0
15be: movs r0, r0
15c0: movs r0, r0
15c2: movs r0, r0
15c4: movs r0, r0
15c6: movs r0, r0
15c8: movs r0, r0
15ca: movs r0, r0
15cc: movs r0, r0
15ce: movs r0, r0
15d0: movs r0, r0
15d2: movs r0, r0
15d4: movs r0, r0
15d6: movs r0, r0
15d8: movs r0, r0
15da: movs r0, r0
15dc: movs r0, r0
15de: movs r0, r0
15e0: movs r0, r0
15e2: movs r0, r0
15e4: movs r0, r0
15e6: movs r0, r0
15e8: movs r0, r0
15ea: movs r0, r0
15ec: movs r0, r0
15ee: movs r0, r0
15f0: movs r0, r0
15f2: movs r0, r0
15f4: movs r0, r0
15f6: movs r0, r0
15f8: movs r0, r0
15fa: movs r0, r0
15fc: movs r0, r0
15fe: movs r0, r0
1600: bkpt #0xef
1602: udf #0xad