# Štruktúra projektu a konvencie

## Adresáre projektu

```
<root>
├── App/                      ← kód vašej aplikácie
│   ├── Controllers/          ← kontroléry (HomeController.php, ...)
│   ├── Models/               ← modely (Post.php, ...)
│   ├── Views/                ← pohľady
│   │   ├── Home/             ← pohľady kontroléra Home (index.view.php, ...)
│   │   ├── Layouts/          ← rozloženia stránok (root.layout.view.php, ...)
│   │   └── _Error/           ← pohľad na zobrazenie chýb
│   └── Configuration.php     ← konfigurácia aplikácie
├── Framework/                ← zdrojové kódy frameworku (nemeňte)
├── public/                   ← verejne dostupný adresár (document root)
│   ├── index.php             ← vstupný bod aplikácie
│   ├── css/, js/, images/    ← statické súbory
│   └── uploads/              ← nahrané súbory (je potrebné ho vytvoriť)
└── docker/                   ← konfigurácia Docker
    ├── docker-compose.yml
    ├── .env                  ← prihlasovacie údaje k DB
    └── sql/                  ← SQL skripty na inicializáciu DB
```

Svoj kód píšte len do adresárov `App` a `public` (prípadne `docker/sql`). Do adresára `Framework` nezasahujte, môžete však jeho triedy použiť ako vzor
alebo z nich dediť.

## Vlastné triedy

Okrem kontrolérov a modelov môžete vytvárať aj ďalšie triedy (napr. pomocné triedy, vlastný autentifikátor). Framework ich načíta automaticky, ak dodržíte
pravidlo, že __menný priestor zodpovedá adresáru__ a __názov triedy zodpovedá názvu súboru__. Napr. trieda `App\Helpers\Formatter` musí byť v súbore
`App/Helpers/Formatter.php`. Pozor na veľké a malé písmená, v OS Linux (aj v _Docker_ kontajneri) sa súbor s iným zápisom nenájde.

```php
<?php

namespace App\Helpers;

class Formatter
{
    public static function date(string $dbDate): string
    {
        return date('j. n. Y', strtotime($dbDate));
    }
}
```

## Konvencie pomenovania

| Čo | Konvencia | Príklad |
|---|---|---|
| Kontrolér | `App\Controllers\<Názov>Controller`, súbor `App/Controllers/<Názov>Controller.php` | `PostController` |
| Akcia | verejná metóda kontroléra s parametrom `Request $request` a návratovou hodnotou `Response` | `public function edit(Request $request): Response` |
| URL adresa akcie | `?c=<názov kontroléra>&a=<názov akcie>` | `?c=post&a=edit&id=5` |
| Pohľad | `App/Views/<Názov kontroléra>/<akcia>.view.php` | `App/Views/Post/edit.view.php` |
| Rozloženie | `App/Views/Layouts/<názov>.layout.view.php` | `root.layout.view.php` |
| Model | `App\Models\<Názov>` v jednotnom čísle, súbor `App/Models/<Názov>.php` | `Post` |
| DB tabuľka | názov modelu malými písmenami v množnom čísle | `posts` |
| Primárny kľúč | stĺpec `id` s `AUTO_INCREMENT` | `id` |
| Cudzí kľúč | názov modelu s malým začiatočným písmenom + `Id` (pri `SnakeConventions` `_id`) | `userId` (`user_id`) |
| Atribúty modelu | `protected`, rovnaký názov ako stĺpec v DB | `protected ?string $text = null;` |

## Konfigurácia aplikácie

Konfigurácia sa nachádza v triede `App\Configuration` (súbor `App/Configuration.php`) vo forme konštánt:

| Konštanta | Význam |
|---|---|
| `APP_NAME` | Názov aplikácie (zobrazuje sa napr. v titulku stránky). |
| `FW_VERSION` | Verzia frameworku. |
| `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS` | Prihlasovacie údaje k databázovému serveru. |
| `LOGIN_URL` | URL adresa prihlasovacej stránky, na ktorú sa presmeruje neprihlásený používateľ. |
| `ROOT_LAYOUT` | Názov predvoleného rozloženia stránky. |
| `SHOW_SQL_QUERY` | Ak je `true`, na konci stránky sa zobrazia vykonané SQL dopyty. |
| `DB_CONVENTIONS_CLASS` | Trieda s konvenciami pomenovania tabuliek a stĺpcov (`DefaultConventions` alebo `SnakeConventions`). |
| `SHOW_EXCEPTION_DETAILS` | Ak je `true`, pri chybe sa zobrazia jej detaily (súbor, riadok, zásobník volaní). |
| `AUTH_CLASS` | Trieda autentifikátora. Ak konštantu zakomentujete, autentifikácia bude vypnutá (používateľ nebude nikdy prihlásený). |
| `ERROR_HANDLER_CLASS` | Trieda, ktorá spracováva chyby. |
| `UPLOAD_DIR` | Adresár na ukladanie nahraných súborov (relatívne k adresáru `public`). |
| `UPLOAD_URL` | URL adresa, na ktorej sú nahrané súbory dostupné. |
| `MODEL_REQUIRE_FILLABLE` | Ak je `true` (predvolené), metóda `setFromRequest()` vyžaduje zoznam povolených atribútov (`$fillable`). Pozri [Ukladanie modelu do DB](16-Ukladanie-modelu-do-DB). |
| `CONTENT_SECURITY_POLICY` | Voliteľné pravidlá _Content-Security-Policy_, ktoré sa posielajú s HTML stránkami a určujú, odkiaľ môže stránka načítať skripty, štýly, obrázky a pod. Predvolená hodnota `null` znamená, že ochrana je vypnutá. Pozri [Bezpečnosť](27-Bezpečnosť). |
| `CONTENT_SECURITY_POLICY_REPORT_ONLY` | Platí len pri zapnutej CSP. Ak je `true` (predvolené), prehliadač pravidlá nevynucuje, porušenia len hlási v konzole. Ak je `false`, pravidlá sa vynucujú. |
| `IDENTITY_SESSION_KEY` | Kľúč, pod ktorým sa v _session_ ukladá prihlásený používateľ. |

Do triedy `Configuration` môžete pridať aj vlastné konštanty, ktoré budete v aplikácii potrebovať, napr. `public const POSTS_PER_PAGE = 10;`.
