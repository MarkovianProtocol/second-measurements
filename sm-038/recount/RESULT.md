# Independent recount: Binance PoR, BTC address bc1p7x4a…n0wley

Built on a separate path. No NOTES.md or earlier scripts were read. Sources: Binance's zips (HotCold CSVs) and Binance's public API (auditProofSnapshotCondition plus userReserveAuditProofSnapshot, saved under api/). Chain data came from blockstream.info (Esplora) and was cross-checked on blockchain.info for the target address. mempool.space was not used.

## 1. Target address on-chain
Full history: 6 txs, and blockstream and blockchain.info agree on every one.

| block | date (UTC) | net | balance after |
|---|---|---|---|
| 942439 | 27 Mar | +0.10000000 | 0.10000000 |
| 942567 | 28 Mar | +1999.98998423 | 2000.08998423 |
| 942568 | 28 Mar | −0.02000157 | 2000.06998266 |
| 942569 | 28 Mar | −2000.00000456 | **0.06997810** |
| 961876 | 10 Aug | +1999.99990013 | 2000.06987823 |
| 961878 | 10 Aug | −2000.06987823 | 0 |

Every Apr–Jul snapshot block (943129, 947348, 951913, 956140) has a balance of 0.0699781. The Aug block also has 0.0699781 if it is the true 1 Aug block (960481), but 0 at block 962079, the height the file states. The file lists 2000.069978 in Apr, May, Jun, Jul and Aug. That equals on-chain 0.0699781 + exactly 2000 (shown to 6 dp). The address is absent from the Mar and Sep files.

## 2–3. API vs file
In every month from Mar to Sep, the file's BTC rows summed across the BTC, BSC and ETH networks reproduce the API's exchangeBalance to within 0.002 BTC. The Ceffu rows reproduce thirdPartyCustody to within 0.0013 BTC. binanceLiability = exchangeBalance + thirdPartyCustody. **The 2,000 BTC row is inside the published total.** The deposit files contain no BTC rows.

## 4. Ratio after removing the overstatement (2000.069978 − 0.0699781 = 1999.9999999 BTC)
| month | customerLiability | published ratio | recomputed ratio | recomputed surplus (BTC) |
|---|---|---|---|---|
| Apr | 618,951.271 | 100.030% | **99.707%** | −1,815.1 |
| May | 606,742.388 | 100.219% | **99.889%** | −674.4 |
| Jun | 632,580.340 | 100.202% | **99.886%** | −724.1 |
| Jul | 640,295.680 | 100.076% | **99.763%** | −1,515.4 |
| Aug | 656,644.187 | 100.251% | **99.947%** | −351.1 |

Mar (100.053%) and Sep (100.160%) do not list the address.

## 5. Spot checks (50 random BTC-network rows, seed 20261221; spot.json, spot.log, aug_recheck.log)
- Apr–Jul, 40 rows: 39 match within 0.00005 BTC (display rounding). One row in May, bc1qlupspe…g30, is listed at 1469.992732 against an on-chain 1469.99606436, a gap of −0.0033 that understates the balance. The on-chain value is the same at every block from 947340 to 947360.
- Aug, 10 rows: 5 do not match at the stated height 962079, but **all 10 match exactly at block 960481** (the last block before 1 Aug 00:00 UTC). The Aug balances are as of about 960481, even though the file and the API label state 962079 (mined 12 Aug 03:16 UTC).

## Agreement with claim
Agrees on: the listed amount, the 0.0699781 on-chain balance in Apr–Jul, and every month published ≥100% / recomputed <100%. Precision for Aug: the true 1 Aug balance is 0.0699781, but the address held 0 at the stated height 962079, and Binance's Aug height label does not match the block its balances reflect.
