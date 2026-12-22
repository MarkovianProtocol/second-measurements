# SM-038: where the coins went (transaction trace)

Full transaction histories of the two listed and two unlisted addresses, from blockstream.info (read 21 Dec 2026), and the hops traced by the skeptic gate (GATE_skeptic_2026-12-21.md).

## bc1p7x4aaws8t8cmmccu39kun6cajglx6ntuta7lhyxjt2cwrw4k89zqn0wley

| height | time (UTC) | txid | in (BTC) | out (BTC) | balance after |
|---|---|---|---|---|---|
| 942439 | 2026-03-27 07:41:12 | cf729fe2e40a827d951fd79663a708f7cacc59f007c2956b6d3c7dd5bb5505e0 | 0.10000000 | 0.00000000 | 0.10000000 |
| 942567 | 2026-03-28 04:10:09 | 297d0f04aa85094c138bc8cf88b6f514cf49336e014cbdeb71c56ca73dca3a61 | 1999.98998423 | 0.00000000 | 2000.08998423 |
| 942568 | 2026-03-28 04:16:51 | 4a50693e9bfcbdacccafdb987241a5bdf3060753e77ac785f7af3cef306c07d0 | 0.07999843 | 0.10000000 | 2000.06998266 |
| 942569 | 2026-03-28 04:23:19 | da886697def5dac3db2903659ad36ff52ed877f179a7dc4886c9fa8ef7e5f6b1 | 0.06997810 | 2000.06998266 | 0.06997810 |
| 961876 | 2026-08-10 12:55:58 | 62cddbe345b40fc8ad14d90ab8f6fd8ed26ee49b4c96b8469002f0d494c94d7a | 1999.99990013 | 0.00000000 | 2000.06987823 |
| 961878 | 2026-08-10 13:21:07 | 13ea49827fc5f932d623a1ff76659af8f90e3e7a88df523fd1bf5546c8f4a38e | 0.00000000 | 2000.06987823 | 0.00000000 |

## bc1pe2dd6yl4q8uywyx2wd4r3vq2tzzs4ujayzdzmfsky0w743g3rf3qm7cyu8

| height | time (UTC) | txid | in (BTC) | out (BTC) | balance after |
|---|---|---|---|---|---|
| 942569 | 2026-03-28 04:23:19 | da886697def5dac3db2903659ad36ff52ed877f179a7dc4886c9fa8ef7e5f6b1 | 2000.00000000 | 0.00000000 | 2000.00000000 |
| 961123 | 2026-08-05 06:44:47 | a5c26eeed1d7baff7d4558606a3d323e86a6b9ded3083797551c09a6ad89b424 | 0.00000000 | 2000.00000000 | 0.00000000 |

## bc1q9n7j6a5wwru6tad9xrlncnagresvyjt96pl3en

| height | time (UTC) | txid | in (BTC) | out (BTC) | balance after |
|---|---|---|---|---|---|
| 957142 | 2026-07-08 08:07:48 | 22c9352bd0383da4be4be3dfefbe23eec5f8adfeeb3f06c78b3003446b30eed4 | 0.00600000 | 0.00000000 | 0.00600000 |
| 957150 | 2026-07-08 09:33:08 | aa0834fad62b273b6891da9cfaceee7fb99982a8e1b798fa67f5162efa5574ac | 0.00099694 | 0.00600000 | 0.00099694 |
| 958266 | 2026-07-16 08:42:16 | 23298dcc9d23e215a90f675fbac86f69c6843c55b4b9558af94ff9a6b76fda4c | 0.00086854 | 0.00099694 | 0.00086854 |
| 958844 | 2026-07-20 08:00:59 | 779106c3a92cdd28c63e1d3e51c2cb3770b4fa78439c673b4cd1d9d451b8919c | 0.01870762 | 0.00000000 | 0.01957616 |
| 959826 | 2026-07-27 11:09:52 | eb013fac7dec8d46eb697df6a43659cd878829c3e1e3e0ca6d7c162526439db4 | 1200.00000000 | 0.00000000 | 1200.01957616 |
| 960849 | 2026-08-03 09:51:32 | d0991bc4a944d8a545783e6b255132951880403650f2d0526359ecc3585c0ccf | 0.01870320 | 1200.01870762 | 0.01957174 |
| 973381 | 2026-10-27 10:08:52 | 9c08ba7be99e91637b12ce80c07464517e6b8e90228e27372474b46434b13f65 | 100.00000000 | 0.00000000 | 100.01957174 |

## bc1pjcruxng04dqwry7szl348ez4u7zhd9vq98cs8edndjeqerkyq2dsqk3tur

| height | time (UTC) | txid | in (BTC) | out (BTC) | balance after |
|---|---|---|---|---|---|
| 957150 | 2026-07-08 09:33:08 | aa0834fad62b273b6891da9cfaceee7fb99982a8e1b798fa67f5162efa5574ac | 0.00500000 | 0.00000000 | 0.00500000 |
| 960849 | 2026-08-03 09:51:32 | d0991bc4a944d8a545783e6b255132951880403650f2d0526359ecc3585c0ccf | 1200.00000000 | 0.00000000 | 1200.00500000 |

## Hops traced by the skeptic gate

### The 2,000 BTC: a closed loop out of and back into 3M219KR (the second-largest bitcoin address in every Binance file)
| block / UTC | tx | movement |
|---|---|---|
| 942174 25 Mar 15:38 | e43ceb49… | 3M219KR → bc1qx037wny… 0.1 (test) |
| 942176 25 Mar 16:21 | 6d7a3e12… | 3M219KR (4,707.112 in) → **bc1qx037wny… 2,000.0**, change 2,707.11 → 3GdMytxx… |
| 942439 27 Mar 07:41 | cf729fe2… | bc1qx037 2,000 → bc1qrwaedc… 1,999.98998911 + bc1p7x4a 0.1 |
| 942567 28 Mar 04:10 | 297d0f04… | bc1qrwaedc → bc1p7x4a 1,999.98998423 |
| 942568 28 Mar 04:16 | 4a50693e… | bc1p7x4a 0.1 → bc1qx037 0.02 (+ change); 0f0d0254… sends that 0.02 back to **3M219KR** |
| 942569 28 Mar 04:23 | da886697… | bc1p7x4a (2,000.0699781 in) → **bc1pe2dd6yl4q8uywyx2wd4r3vq2tzzs4ujayzdzmfsky0w743g3rf3qm7cyu8 2,000.0**, change 0.0699781 back to itself |
| 961123 5 Aug 06:44 | a5c26eee… | bc1pe2dd (one UTXO, never touched in between) → bc1pdh0sp… 1,999.999904 |
| 961876 10 Aug 12:55 | 62cddbe3… | bc1pdh0sp → bc1p7x4a 1,999.99990013 |
| 961878 10 Aug 13:21 | 13ea4982… | bc1p7x4a (everything) → **3M219KR 2,000.06987534** |

bc1pe2dd has exactly two transactions. It held 2,000.0 BTC at every label block from 1 Apr (943129) to 1 Aug (960481).
None of bc1qx037, bc1qrwaedc, bc1pe2dd or bc1pdh0sp is listed in any 2026 file.

### The 1,200 BTC: still sitting at an unlisted address
| block / UTC | tx | movement |
|---|---|---|
| 957142 8 Jul | 22c9352b… | bc1qm34l (listed hot wallet) → bc1q9n7j 0.006 |
| 957150 8 Jul | aa0834fa… | bc1q9n7j → **bc1pjcruxng04dqwry7szl348ez4u7zhd9vq98cs8edndjeqerkyq2dsqk3tur 0.005** (test) |
| 959826 27 Jul | eb013fac… | 15-input consolidation incl. 3M219KR, 3AQ8bAh8, 3JqPhvKk (all listed) → bc1q9n7j 1,200.0 + 34ryUknR… 5,564.89 (listed from Aug) |
| 960849 3 Aug 09:51 | d0991bc4… | bc1q9n7j (1,200 + 0.0187 in) → **bc1pjcrux 1,200.0**, change 0.0187032 back to itself |

bc1pjcrux has two transactions and has spent nothing. It holds 1,200.005 BTC now and at every label block from 1 Sep
(964957) to 1 Dec (978255). It is not listed in any file. The 100 BTC in on 27 Oct (9c08ba7b…) came from 3FJ9hQuR…,
which is listed.

### The 4 Nov extra 600
Not found. None of the listed addresses' cached histories show a 600/1,800 move between blocks 972000 and 974457. Only
100- and 500-BTC flows show up (bc1qhp7n…, bc1qm34l…). Still open.

