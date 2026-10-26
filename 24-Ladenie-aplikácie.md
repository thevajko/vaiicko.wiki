# Ladenie aplikácie

Pri vývoji aplikácie budete často potrebovať zistiť, aké hodnoty majú premenné, ktorou vetvou programu sa vykonávanie uberá, alebo prečo aplikácia
nefunguje podľa očakávania. V tejto kapitole nájdete niekoľko spôsobov, ako na to.

## Výpisy v kontroléri nefungujú

Prvé, čo zrejme skúsite, je vypísať hodnotu premennej v kontroléri príkazom `echo`, `print_r()` alebo `var_dump()`. Framework to však nedovolí a zobrazí
chybu:

```
500 - It is not allowed to send any output (e.g. echo) from the controller.
```

Kontrolér totiž nesmie generovať výstup priamo, všetko, čo sa posiela prehliadaču, musí byť súčasťou odpovede (pohľadu, JSON a pod.). To isté platí aj
pre modely a ďalšie triedy, ktoré kontrolér volá. Namiesto toho použite niektorý z nasledujúcich spôsobov.

## Výpis v pohľade

Hodnotu premennej pošlite do pohľadu a vypíšte ju tam. V pohľade výpisy fungujú, značka `<pre>` zabezpečí čitateľné formátovanie:

```php
<pre><?php var_dump($post) ?></pre>
```

## Výpis vo forme JSON

Ak potrebujete rýchlo zistiť, aké dáta akcia pripravila, dočasne ich vráťte ako JSON. Prehliadač (napr. Firefox) ich zobrazí prehľadne:

```php
return $this->json(['post' => $post, 'request' => $request->post()]);
```

## Výnimka s hodnotou premennej

Ak chcete zastaviť vykonávanie programu na konkrétnom mieste a zobraziť hodnotu, vyhoďte výnimku. Framework ju zobrazí aj s miestom, kde vznikla:

```php
throw new \Exception(print_r($data, true));
```

## Zápis do logu

Funkcia `error_log()` zapíše text do logu web servera a aplikácia pritom normálne pokračuje. Je to vhodné napr. pri ladení presmerovaní alebo AJAX
volaní, kde výpis na obrazovke nevidno:

```php
error_log('Ukladám príspevok: ' . print_r($post, true));
```

V _Docker_ konfigurácii si log zobrazíte príkazom `docker compose logs -f web` (v adresári `docker`), alebo v aplikácii _Docker Desktop_ v detaile
kontajnera `web`.

## Xdebug

Najpohodlnejší spôsob ladenia je __debugger__, ktorý umožňuje zastaviť program na zvolenom riadku (_breakpoint_), krokovať ho a prezerať si hodnoty
všetkých premenných. Web server v _Docker_ konfigurácii obsahuje rozšírenie [Xdebug 3](https://xdebug.org/), ktoré je nastavené tak, že sa pri
__každej__ žiadosti pokúsi pripojiť k vývojovému prostrediu na porte __9003__. Stačí teda, aby vaše vývojové prostredie na tomto porte „počúvalo“.

### PhpStorm

1. V nastaveniach (_Settings → PHP → Debug_) skontrolujte, že port _Xdebug_ je __9003__.
2. V nastaveniach _Settings → PHP → Servers_ pridajte server s názvom `localhost`, hostiteľom `localhost` a portom `80`. Zaškrtnite _Use path mappings_
   a koreňovému adresáru projektu priraďte cestu na serveri `/var/www/html`.
3. Zapnite počúvanie ikonou telefónu _Start Listening for PHP Debug Connections_ (alebo cez menu _Run_).
4. Kliknutím vedľa čísla riadku nastavte _breakpoint_ a otvorte stránku v prehliadači.

> __Poznámka:__ Ak krok 2 vynecháte, PhpStorm sa pri prvom pripojení sám opýta na nastavenie servera a mapovanie ciest.

### Visual Studio Code

1. Nainštalujte rozšírenie __PHP Debug__ (autor _Xdebug_).
2. V projekte vytvorte súbor `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Listen for Xdebug",
            "type": "php",
            "request": "launch",
            "port": 9003,
            "pathMappings": {
                "/var/www/html": "${workspaceFolder}"
            }
        }
    ]
}
```

3. Spustite ladenie (_Run and Debug → Listen for Xdebug_), nastavte _breakpoint_ a otvorte stránku v prehliadači.

### Ak sa debugger nepripojí

* Skontrolujte, či počúvate na porte 9003 a či ho neblokuje firewall.
* Skontrolujte mapovanie ciest. Adresár projektu je v kontajneri pripojený ako `/var/www/html`.
* _Xdebug_ sa pripája na adresu `host.docker.internal`. Na Windows a macOS (_Docker Desktop_) funguje automaticky. V OS Linux s _Docker Engine_ je potrebné
  do služby `web` v súbore `docker-compose.yml` pridať:

```yaml
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

## Stránka sa nezobrazí alebo nefunguje

* __Chyba 404__ – framework nenašiel kontrolér alebo akciu. Skontrolujte parametre `c` a `a` v URL adrese, názov súboru kontroléra (aj veľké a malé
  písmená) a to, či je metóda akcie `public`. Pri zapnutom `SHOW_EXCEPTION_DETAILS` framework pod chybou vypíše aj presný dôvod.
* __JavaScript nefunguje, štýly alebo obrázky sa nenačítajú__ – otvorte konzolu vo vývojárskych nástrojoch prehliadača (F12) a pozrite si chybové
  hlásenia. Ak máte zapnutú ochranu _Content Security Policy_ a v konzole je hlásenie „Refused to ... because it violates the following Content
  Security Policy directive“ (bez predpony `[Report Only]`), zdroj zablokovala práve ona. Hlásenia s predponou `[Report Only]` nič neblokujú,
  upozorňujú však na kód, ktorý po vynútení pravidiel prestane fungovať. Najčastejšou príčinou je JavaScript alebo atribút `style` priamo v HTML
  kóde, alebo zdroj z iného servera. Pozri [Bezpečnosť](27-Bezpečnosť).

## Ladenie SQL dopytov a chýb

* Ak potrebujete vidieť, aké SQL dopyty framework vykonal, použite nastavenie `SHOW_SQL_QUERY` (pozri [Ladenie SQL dopytov](19-Ladenie-SQL-dopytov)).
* Pri chybe framework zobrazí jej popis, súbor a riadok, kde vznikla, ak je zapnuté `SHOW_EXCEPTION_DETAILS` (pozri [Ošetrovanie chýb](23-Ošetrovanie-chýb)).
  Pozorne si prečítajte celý výpis. Pod hlavnou chybou sú vypísané aj pôvodné výnimky (napr. `PDOException`), v ktorých je často skutočná príčina chyby.
* Pri ladení AJAX volaní použite vývojárske nástroje prehliadača (klávesa F12), kartu _Network_ (Sieť). Uvidíte tam každú žiadosť, jej parametre aj
  odpoveď servera, vrátane chybových hlásení.
