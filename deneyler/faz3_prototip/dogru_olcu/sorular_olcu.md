# Doğru ölçü: emin olunmayan değerler (B) ve yoruma dayanan bağlamalar

Kaynak `dogru_olcu/o<kod>.py`. B: yazılmamış ya da şüpheli (varsayılanla kullanılıyor, boy hatası ölçümüne girmez).
T: başka yazılı sayılardan türetilmiş. Durum: hepsi **kullanıcı onayı bekliyor** (2026-12-06).

## 01 (kullanıcı onayı bekliyor)

(B yok)

## 02 (kullanıcı onayı bekliyor)

(B yok)

## 03 (kullanıcı onayı bekliyor (plan_03 taslağı))

- E1[0] (duvar): 03-S1, şimdilik 57
- E4[0] (duvar): 03-S3, şimdilik 17
- E5[0] (duvar): 03-S4, şimdilik 97
- E6[0] (duvar): 03-S5, şimdilik 196
- E9[0] (duvar): 03-S9, şimdilik 23
- E9[1] (kapi): 03-S10, şimdilik 61
- E9[2] (duvar): 03-S11, şimdilik 31
- E10[0] (duvar): 03-S6, şimdilik 5
- E12[0] (duvar): 03-S6, şimdilik 5

Notlu bağlamalar:
- "57" → E1: 52 olabilir (S1)
- "56" → E4: 17 mi 56 mı (S3)
- "97" → E5: 98 olabilir
- "5" → E10: 55 olabilir (S6)

## 04 (kullanıcı onayı bekliyor (plan_04 taslağı))

- W5[2] (duvar): 04-S1, şimdilik 67.5
- W7[0] (duvar): 04-S8, şimdilik 8
- W7[1] (kapi): 04-S7, şimdilik 94
- W8[0] (duvar): 04-S16, şimdilik 116 — 24 + 100 − 8 (S16: 24'ün anlamı)

Notlu bağlamalar:
- "238" → W2: kenar toplamı 236 (S2)
- "164,5" → ('W7', 2): koridor tarafından; Oda 2 tarafında 163 (S14)
- "?" → ('W5', 2): karalanmış (S1)

## 05 (kullanıcı onayı bekliyor (Claude taslağı, bağlamalar yorum))

- F4[0] (duvar): 05-F4, şimdilik 99
- F5[0] (duvar): 05-60, şimdilik 60
- F2[0] (duvar): 05-F2, şimdilik 71
- G1[0] (duvar): 05-945, şimdilik 94.5
- X1[0] (duvar): 05-X1, şimdilik 70
- X1[2] (duvar): 05-73, şimdilik 73
- G2[0] (duvar): 05-98, şimdilik 98
- H5[0] (kapi): 05-kapi, şimdilik 88

Notlu bağlamalar:
- "94,5" → G1: 95,5 / 96,5 olabilir
- "98" → G2: 90 olabilir
- "235" → F6: 41,5 + 105,5 + 83 = 230 ≠ 235
- "60" → F5: 160 olabilir
- "73" → ('X1', 2): 23 olabilir
- "?" → ('H5', 0): karalanmış, 88?

## 06 (kullanıcı onayı bekliyor (Claude taslağı, güven düşük))

- S5a[0] (duvar): 06-S5a, şimdilik 421
- Y1[0] (bosluk): 06-Y1, şimdilik 308
- P1[0] (duvar): 06-P1, şimdilik 483
- O1[0] (duvar): 06-O1, şimdilik 167
- N1[1] (kapi): 06-N1-kapi, şimdilik 60
- N4[0] (duvar): 06-N4, şimdilik 20
- Y2[0] (bosluk): 06-Y2, şimdilik 183

Notlu bağlamalar:
- "483" → P1: yorum
- "435" → S4: salon tarafı; Oda 1 tarafı 422
- "167" → O1: yorum

## 07 (güvenilir değil; başarı ölçütü dışı)

- T2[0] (duvar): 07-T2, şimdilik 100
- T3[0] (duvar): 07-T3, şimdilik 100
- T4[0] (duvar): 07-T4, şimdilik 100
- T5[0] (duvar): 07-T5, şimdilik 100
- T6[0] (duvar): 07-T6, şimdilik 100
- T8[0] (duvar): 07-T8, şimdilik 100
- T9[0] (duvar): 07-T9, şimdilik 100
- T10[0] (duvar): 07-T10, şimdilik 100
- T11[0] (duvar): 07-T11, şimdilik 100
- T12[0] (duvar): 07-T12, şimdilik 100
- R2[0] (duvar): 07-R2, şimdilik 100
- SA1[0] (duvar): 07-SA1, şimdilik 100
- Wr1[0] (duvar): 07-Wr1, şimdilik 100
- Wt[0] (duvar): 07-Wt, şimdilik 100
- Wl2[0] (duvar): 07-Wl2, şimdilik 100
- Wlt[0] (duvar): 07-Wlt, şimdilik 100
- B1[0] (duvar): 07-B1, şimdilik 100
- Bk[0] (duvar): 07-Bk, şimdilik 100
- L1[0] (duvar): 07-L1, şimdilik 100
- S1[0] (duvar): 07-S1, şimdilik 100
- S2[0] (duvar): 07-S2, şimdilik 100
- S3[0] (duvar): 07-S3, şimdilik 100
- Wr2[0] (duvar): 07-Wr2, şimdilik 100
- SAr[0] (duvar): 07-SAr, şimdilik 100
- SAb[0] (duvar): 07-SAb, şimdilik 100
- P1[0] (duvar): 07-P1, şimdilik 100

Notlu bağlamalar:
- "106" → B0: WC altı

## i03 (kullanıcı onayı bekliyor)

- O_SOL[0] (duvar): i03-alt-serit, şimdilik 115 — 0,80 + (0,30 → 0,50) − 0,15
- I3[2] (duvar): i03-banyo-sag, şimdilik 90
- Y1[0] (bosluk): i03-alt-serit, şimdilik 115
- I8[0] (duvar): i03-I8, şimdilik 90

Notlu bağlamalar:
- "0,80" → ('O_SOL', 0): alt şerit, 0,30 ile

## i04 (kullanıcı onayı bekliyor)

(B yok)

## i05 (kullanıcı onayı bekliyor)

- C1L[0] (duvar): i05-oran, şimdilik 245
- C1R[0] (duvar): i05-oran, şimdilik 395
- D1R[0] (duvar): i05-oran, şimdilik 400
- C2B[0] (duvar): i05-oran, şimdilik 200
- D2T[0] (duvar): i05-oran, şimdilik 215
- D2B[0] (duvar): i05-oran, şimdilik 215
- CH3T[0] (duvar): i05-oran, şimdilik 107
- C_R[0] (duvar): i05-oran, şimdilik 143
- Y_SAM[0] (bosluk): i05-oran, şimdilik 71
