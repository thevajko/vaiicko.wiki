# Ladenie SQL dopytov

Pri použití metód frameworku na spoluprácu s DB serverom vývojár nevidí, aký SQL dopyt framework zostaví. Najmä pri zložitejších SQL dopytoch toto môže
predstavovať problém, pretože ani na úrovni DB nie je jednoduché zistiť, aký dopyt bol presne vykonaný. Framework Vaííčko dokáže pomocou nastavenia v
konfigurácii zapnúť ladenie SQL dopytov. Stačí, ak v triede `Config\Configuration` nastavíte konštantu `SHOW_SQL_QUERY` na hodnotu `true`. Po tejto zmene,
framework pri každej akcii, kde sa nachádza nejaký SQL dopyt na konci pohľadu zobrazí všetky SQL dopyty (môže ich byť aj viac). Zároveň zastaví
presmerovanie na inú akciu (ak bolo nejaké požadované), aby vypísané SQL dopyty zostali zobrazené:

![Výstup ladenia SQL príkazov!](images/sql_debugging.png "Výstup ladenia SQL príkazov")

