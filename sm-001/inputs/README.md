# SM-001: inputs

Google's log entries (image_info.txt, read 4 December 2026 at size 1,481, with its checkpoint) and the factory image files listed on developers.google.com/android/images on 28 December 2026. The log only grows, so its first 1,109 and 1,163 entries are the log of 15 and 30 September. Google's page was not saved in September; the script cuts the December list to builds dated 5 September 2026 or earlier and gets the published counts for both days. An image Google removed and one it added since would cancel out in the total, so this is a rebuild, not the original reading.

Run: `python3 recount.py` (Python 3, standard library). Added 28 December 2026.
