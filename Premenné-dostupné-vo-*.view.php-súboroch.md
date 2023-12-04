# View premenné

V súboroch s koncovkou *.view.php (pohľady a rozloženia) máte automaticky dostupné nasledujúce všeobecne dostupné premenné:

| Premenná    | Typ                           | Význam      |
| ----------- | ----------------------------- | ----------- |
| `$auth`     | \App\Core\IAuthenticator      | Inštancia `IAuthenticator` používaná v aplikácii, konkretna trieda sa nastavuje v `Configuration::AUTH_CLASS` |
| `$link`     | \App\Core\LinkGenerator       | Generátor odkazov, obsahuje metódu url, pomocou ktorej je možné generovať odkazy v aplikácii  |

V prípade pohľadov máme k dispozícii okrem hore uvedených ešte nasledovné premenné:

| Premenná    | Typ                           | Význam      |
| ----------- | ----------------------------- | ----------- |
| `$data`     | mixed, štandartne array       | Dáta poslané do pohľadu z kontrolera |
| `$layout`   | ?string                       | Premenná neslúži na čítanie ale len na zápis, nastavuje sa pomocou nej rozloženie, ktoré sa má použiť pri vykreslení aktuálneho pohľadu. Základne rozloženie, ktoré sa použije je definované v `Configuration::ROOT_LAYOUT` v prípade, že ho chceme prepísať, môžme špecifikovať názov rozloženia, ktoré sa použije (bez prípony  `.layout.view.php`. V prípade, že daný pohľad nepotrebuje žiadne rozloženie, je možné nastaviť hodnotu `null`. |

V rozložení máme k dispozícii okrem všeobecných premenných k dispozícii:
| Premenná        | Typ          | Význam      |
| --------------- | ------------ | ----------- |
| `$contentHTML`  | string       | Vygenerovaný html kód pohľadu, ktorý je potrebné vložiť do rozloženia. |
