# Bezpečnosť

Webová aplikácia je dostupná komukoľvek, preto musí počítať s tým, že niektorí používatelia budú posielať úmyselne upravené žiadosti. Framework niektoré
útoky sťažuje, ale za bezpečnosť aplikácie je zodpovedný vývojár. V tejto kapitole sú zhrnuté najdôležitejšie zásady.

> __Základné pravidlo:__ Všetko, čo prichádza od používateľa (GET a POST parametre, cookies, nahrané súbory, HTTP hlavičky), môže obsahovať čokoľvek.
> Nikdy tomu slepo neverte.

## XSS (Cross-Site Scripting)

Ak aplikácia vypíše text od používateľa do HTML stránky bez úpravy, útočník môže do stránky vložiť vlastný JavaScript, ktorý sa spustí v prehliadači
iných používateľov (napr. príspevok s textom `<script>...</script>`).

__Ochrana:__ Každý text, ktorý pochádza od používateľa (aj ten, ktorý je uložený v databáze), vypisujte v pohľade cez funkciu `e()`. Funkcia je
dostupná v celej aplikácii a nahradí znaky so špeciálnym významom v HTML (`<`, `>`, `&`, `"`, `'`) ich HTML entitami, takže sa zobrazia ako text
a prehliadač ich nevykoná. Hodnotu `null` vypíše ako prázdny reťazec:

```php
<p><?= e($post->getText()) ?></p>
<input type="text" name="title" value="<?= e($title) ?>">
```

Funkcia `e()` nestačí v týchto situáciách:

* __URL adresa od používateľa__ (napr. odkaz na web v profile) – hodnota `javascript:alert(1)` je po ošetrení stále platný odkaz, ktorý spustí JavaScript.
  Pred uložením overte, že adresa začína `http://` alebo `https://`.
* __Dáta vložené do JavaScriptu__ – dáta pre JavaScript odovzdávajte cez atribúty `data-` (pozri [JavaScript a AJAX](29-JavaScript-a-AJAX)), alebo
  pomocou funkcie `json_encode()` s príznakmi `JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT`.

> __Pozor!__ Funkciu `e()` nepoužívajte na HTML kód, ktorý zámerne vytvorila aplikácia, napr. na premennú `$contentHTML` v rozložení. Zobrazil by sa
> ako text so značkami.

## Content Security Policy

Ako ďalšiu, voliteľnú vrstvu ochrany proti XSS môže framework s HTML stránkami posielať HTTP hlavičku _Content-Security-Policy_ (CSP). Ňou
prehliadaču oznamuje, odkiaľ smie stránka načítať skripty, štýly, obrázky a ďalšie zdroje. Aj keby sa útočníkovi podarilo vložiť do stránky vlastný
skript, prehliadač ho nespustí.

Ochrana je __štandardne vypnutá__: konštanta `CONTENT_SECURITY_POLICY` v súbore `App/Configuration.php` má hodnotu `null` a framework hlavičku
neposiela. Zapnete ju tak, že do konštanty zapíšete pravidlá. Vzorové pravidlá, ktoré nájdete aj v komentári v konfigurácii, povoľujú len vlastné
skripty a štýly a súbory z CDN, z ktorého sa načítava Bootstrap:

```php
public const CONTENT_SECURITY_POLICY = "default-src 'self'; "
    . "script-src 'self' https://cdn.jsdelivr.net; "
    . "style-src 'self' https://cdn.jsdelivr.net; "
    . "img-src 'self' data: https:; "
    . "object-src 'none'; "
    . "base-uri 'self'";
```

Hlavička sa posiela len s odpoveďami, ktoré zobrazujú pohľad (metóda `html()`). Odpovede vo formáte JSON a presmerovania ju neobsahujú.

### Režim „len hlásenie“ a vynútenie pravidiel

Zapnutá CSP môže fungovať v dvoch režimoch, ktoré určuje konštanta `CONTENT_SECURITY_POLICY_REPORT_ONLY`:

| Hodnota | Hlavička | Správanie prehliadača |
|---|---|---|
| `true` (predvolené) | `Content-Security-Policy-Report-Only` | Nič neblokuje, porušenie pravidiel len vypíše do konzoly vo vývojárskych nástrojoch (F12) s označením `[Report Only]`. |
| `false` | `Content-Security-Policy` | Zdroje, ktoré porušujú pravidlá, zablokuje. Stránka je skutočne chránená. |

Odporúčame postupovať takto: aplikáciu od začiatku píšte tak, aby pravidlá neporušovala (JavaScript a štýly len v samostatných súboroch). Potom
CSP zapnite v režime „len hlásenie“, prejdite všetky stránky aplikácie a opravte všetko, čo prehliadač v konzole nahlási ako
`[Report Only] Refused to ...`. Keď už žiadne hlásenia nie sú, nastavte `CONTENT_SECURITY_POLICY_REPORT_ONLY` na `false`:

```php
public const CONTENT_SECURITY_POLICY_REPORT_ONLY = false; // pravidlá sa vynucujú
```

### Čo vzorové pravidlá zakazujú

Vzorové pravidlá majú na vývoj aplikácie tieto dôsledky (v režime „len hlásenie“ sa uvedené situácie len hlásia v konzole, po vynútení
pravidiel prestanú fungovať):

| Čo je zakázané | Riešenie |
|---|---|
| JavaScript priamo v HTML: `<script>...</script>`, atribúty `onclick="..."`, `onsubmit="..."` a pod., odkazy `href="javascript:..."` | JavaScript píšte do súborov v `public/js` a udalosti obsluhujte cez `addEventListener()`. |
| Štýly priamo v HTML: atribút `style="..."` a značka `<style>` | Štýly píšte do súborov v `public/css`, prípadne použite triedy Bootstrapu. |
| Skripty a štýly z iných serverov ako `cdn.jsdelivr.net` | Server doplňte do `script-src`, resp. `style-src`. |
| Obrázky z iných serverov cez nezabezpečený protokol `http://` | Použite adresu `https://` (tie sú povolené), alebo obrázok uložte do `public/images`. |
| Fonty z iných serverov (napr. Google Fonts, ikony Bootstrap Icons z CDN) | Doplňte direktívu `font-src`, napr. `font-src 'self' https://cdn.jsdelivr.net`. |
| Vložené stránky z iných serverov (`<iframe>`, napr. YouTube, mapy) | Doplňte direktívu `frame-src`, napr. `frame-src https://www.youtube.com`. |
| Volania `fetch()` na iné servery | Doplňte direktívu `connect-src`, napr. `connect-src 'self' https://api.example.com`. |

Napríklad pre použitie Google Fonts upravte pravidlá takto:

```php
public const CONTENT_SECURITY_POLICY = "default-src 'self'; "
    . "script-src 'self' https://cdn.jsdelivr.net; "
    . "style-src 'self' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
    . "font-src 'self' https://fonts.gstatic.com; "
    . "img-src 'self' data: https:; "
    . "object-src 'none'; "
    . "base-uri 'self'";
```

> __Tip:__ Porušenie pravidiel nájdete v konzole vo vývojárskych nástrojoch prehliadača (F12) v hlásení „Refused to ... because it violates the
> following Content Security Policy directive: ...“ (v režime „len hlásenie“ s predponou `[Report Only]`). Hlásenie obsahuje aj názov direktívy,
> ktorú treba upraviť.

> __Poznámka:__ Povolenie hodnoty `'unsafe-inline'` v direktíve `script-src` (aby fungoval JavaScript priamo v HTML) má rovnaký účinok, ako keby ste
> ochranu proti XSS vôbec nezapli.

## SQL Injection

Ak hodnotu od používateľa vložíte priamo do textu SQL príkazu, útočník môže zmeniť význam príkazu a napr. získať alebo zmazať dáta.

```php
// ZLE – nikdy takto!
$posts = Post::getAll("`text` LIKE '%" . $request->value('search') . "%'");

// SPRÁVNE – hodnota sa posiela ako parameter
$posts = Post::getAll('`text` LIKE ?', ['%' . $request->value('search') . '%']);
```

__Ochrana:__ Hodnoty od používateľa posielajte vždy ako parametre (znak `?` v podmienke). Pozor na parameter `orderBy` metódy `getAll()`, ten sa do SQL
príkazu vkladá priamo. Ak má používateľ možnosť zvoliť zoradenie, povoľte len hodnoty zo zoznamu:

```php
$allowed = ['newest' => '`id` desc', 'oldest' => '`id` asc', 'text' => '`text` asc'];
$orderBy = $allowed[$request->value('sort')] ?? $allowed['newest'];
$posts = Post::getAll(orderBy: $orderBy);
```

## Heslá

* Heslá nikdy neukladajte v čitateľnej podobe. Ukladajte len ich _hash_ vytvorený funkciou `password_hash()` a overujte ich funkciou `password_verify()`.
* Nepoužívajte funkcie `md5()` ani `sha1()`, na hashovanie hesiel nie sú vhodné.
* Pri neúspešnom prihlásení neprezrádzajte, či bol zlý login alebo heslo.

Príklad je v článku [Autentifikácia](25-Autentifikácia).

## Autorizácia a identifikátory v URL adrese

Ak akcia pracuje so záznamom podľa parametra `id`, používateľ môže v URL adrese zmeniť `id` a pokúsiť sa upraviť alebo zmazať cudzí záznam.

__Ochrana:__ V metóde `authorize()` overte, či má používateľ k danému záznamu prístup (pozri [Autorizácia](26-Autorizácia)). Skrytie tlačidiel v pohľade
nestačí.

## Hromadné priradenie atribútov

Metóda `setFromRequest()` nastaví atribúty modelu podľa parametrov žiadosti. Útočník môže do žiadosti pridať aj parametre, ktoré vo formulári nie sú,
napr. `role=admin` alebo `userId=...`, a zmeniť tak atribúty, ktoré meniť nemá (útok _mass assignment_).

__Ochrana:__ Framework preto vyžaduje zoznam povolených atribútov (konštanta `MODEL_REQUIRE_FILLABLE` je štandardne `true`). Zoznam uvediete
v modeli v statickom atribúte `$fillable`, alebo ho pošlete ako druhý parameter metódy `setFromRequest()`. Primárny kľúč metóda nenastaví nikdy.
Podrobnosti sú v článku [Ukladanie modelu do DB](16-Ukladanie-modelu-do-DB). Citlivé atribúty (autor, rola, cena a pod.) do zoznamu nikdy
nezaraďujte a nastavujte ich v kontroléri sami.

## Zmena dát metódou GET a CSRF

Akcie, ktoré menia dáta (uloženie, zmazanie a pod.), vykonávajte len metódou _POST_ a kontrolujte to v akcii (`$request->isPost()`). Odkaz
(metóda _GET_) môže otvoriť aj iná stránka, napr. pomocou obrázka `<img src="http://localhost/?c=post&a=delete&id=5">`.

Iná stránka však môže prehliadač prinútiť odoslať aj formulár metódou _POST_. Prehliadač k žiadosti pripojí cookie so _session_ a aplikácia ju vykoná
v mene prihláseného používateľa. Tento útok sa nazýva __CSRF__ (_Cross-Site Request Forgery_). Framework proti nemu ochranu neobsahuje. Ak ju chcete
doplniť, každý formulár musí obsahovať náhodný token uložený v _session_, ktorý iná stránka nepozná. Jednoduchá pomocná trieda
`App/Helpers/Csrf.php`:

```php
<?php

namespace App\Helpers;

class Csrf
{
    private const KEY = 'csrf_token';

    public static function token(): string
    {
        // session spúšťa framework pri zapnutej autentifikácii (konštanta AUTH_CLASS)
        if (empty($_SESSION[self::KEY])) {
            $_SESSION[self::KEY] = bin2hex(random_bytes(32));
        }
        return $_SESSION[self::KEY];
    }

    public static function isValid(mixed $token): bool
    {
        return is_string($token) && hash_equals(self::token(), $token);
    }
}
```

Do každého formulára pridajte skryté pole:

```php
<input type="hidden" name="csrf" value="<?= \App\Helpers\Csrf::token() ?>">
```

A v akcii, ktorá formulár spracúva, token skontrolujte:

```php
if (!$request->isPost() || !Csrf::isValid($request->post('csrf'))) {
    throw new HttpException(403);
}
```

## Session

Po prihlásení je vhodné zmeniť identifikátor _session_, aby útočník nemohol použiť identifikátor, ktorý získal ešte pred prihlásením (útok _session
fixation_). Framework to automaticky nerobí, môžete to však doplniť do vlastného autentifikátora:

```php
    public function login(string $username, string $password): bool
    {
        $logged = parent::login($username, $password);
        if ($logged) {
            session_regenerate_id(true);
        }
        return $logged;
    }
```

## Nahrávanie súborov

Nahraný súbor môže byť napr. PHP skript, ktorý by sa po otvorení jeho URL adresy na serveri spustil. Typ súboru preto zisťujte z jeho obsahu, ukladajte
ho pod vlastným náhodným názvom a s príponou podľa zisteného typu. Podrobnosti sú v článku [Nahrávanie súborov](21-Nahrávanie-súborov).

## Zobrazovanie chýb

Detaily chýb (súbor, riadok, zásobník volaní, SQL dopyty) pomáhajú pri vývoji, ale útočníkovi prezrádzajú informácie o aplikácii. Pred nasadením
(odovzdaním) aplikácie v súbore `App/Configuration.php` nastavte:

```php
public const SHOW_EXCEPTION_DETAILS = false;
public const SHOW_SQL_QUERY = false;
```

## Kontrolný zoznam

- [ ] Všetky výpisy textov od používateľa sú ošetrené funkciou `e()`.
- [ ] Stránka neobsahuje JavaScript ani štýly priamo v HTML. Ak používate CSP, v konzole prehliadača nie sú hlásenia o jej porušení
      a `CONTENT_SECURITY_POLICY_REPORT_ONLY` je `false`.
- [ ] Všetky SQL dopyty používajú parametre, `orderBy` obsahuje len povolené hodnoty.
- [ ] Heslá sú uložené ako hash z `password_hash()`.
- [ ] Každý kontrolér má metódu `authorize()`, ktorá kontroluje aj vlastníka záznamu.
- [ ] Všetky vstupy sú validované na serveri, nie len v HTML formulári.
- [ ] `setFromRequest()` nastavuje len atribúty uvedené v `$fillable`, citlivé atribúty v zozname nie sú.
- [ ] Akcie meniace dáta sú dostupné len metódou _POST_.
- [ ] Nahrané súbory majú overený typ a náhodný názov.
- [ ] `SHOW_EXCEPTION_DETAILS` a `SHOW_SQL_QUERY` sú vypnuté.
