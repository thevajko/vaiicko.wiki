# Architektúra frameworku

Celý koncept fungovania frameworku _Vaííčko_ je postavený na architektonickom vzore __MVC__ - __Model-View-Controller__. Úlohou frameworku je naučiť sa, ako
MVC architektúra funguje, odľahčiť vývojára od rutinných častí vývoja a sústrediť jeho pozornosť na tvorbu aplikačnej logiky pre vytváranú webovú aplikáciu.

## Použitie architektonického návrhového vzoru MVC

MVC framework, ako už z jeho názvu vyplýva, sa skladá z troch komponentov:

* __Model__ - Tvoria ho triedy, ktoré reprezentujú dátový stav aplikácie. Dáta nemusia byť nutne perzistentne ukladané. Podľa potreby ich je však možné
  ukladať cez napr. dátovú vrstvu do ľubovoľného úložiska, v prípade nášho frameworku do SQL databázy MariaDB. Táto časť je zodpovedná za prácu s dátami,
  ich načítavanie a ukladanie. Nemala by sa v nej vykonávať žiadna aplikačná logika ani generovať odpoveď na žiadosť používateľa.
* __View__ - Je časť architektúry, ktorej úlohou je zobrazenie používateľského rozhrania (pohľadu) pre používateľa. V prípade nášho frameworku je výstup
  tvorený `HTML` kódom v kombinácii s `PHP`. Framework nepoužíva žiadny šablónovací systém, ale na tvorbu šablón je použitý jazyk `PHP`. Ani v tejto
  časti by sa nemala vyskytovať žiadna aplikačná logika, jediná akceptovateľná výnimka je logika pre formátovanie HTML odpovede.
* __Controller__ - Obsahuje triedy, ktoré majú na starosti aplikačnú logiku a reagujú na používateľské vstupy. V prípade webových aplikácií ide o
  reakciu na `HTTP` žiadosť. Po spracovaní žiadosti a vykonaní príslušnej aplikačnej logiky, pripraví (ak je to potrebné) dáta pre pohľad, vytvorí pohľad a pošle používateľovi ako odpoveď na jeho žiadosť. Vrstva takisto komunikuje s modelom, od ktorého získava dáta a žiada ho o ich uloženie. Kontrolér zvyčajne obsahuje aplikačnú logiku spoločnú práve pre jednu entitu.

Proces spracovania požiadavky od používateľa sa riadi procesmi definovanými v architektúre MVC a postupne sa s nimi zoznámite.

## Hlavné časti frameworku

Okrem modelov, pohľadov a kontrolérov, ktoré vytvárate vy, obsahuje framework niekoľko tried, ktoré riadia spracovanie žiadosti. Nemusíte ich meniť, je
však dobré vedieť, akú majú úlohu:

| Trieda | Úloha |
|---|---|
| `Framework\Core\App` | Jadro aplikácie. Vytvorí ostatné objekty, riadi celé spracovanie žiadosti a zachytáva chyby. |
| `Framework\Core\Router` | Z URL parametrov `c` a `a` určí kontrolér a akciu, ktorá sa má vykonať. |
| `Framework\Http\Request` | Obsahuje údaje o žiadosti: GET a POST parametre, nahrané súbory, cookies, hlavičky. |
| `Framework\Core\BaseController` | Predok všetkých kontrolérov. Poskytuje pomocné metódy `html()`, `json()`, `redirect()` a `url()`. |
| `Framework\Http\Responses\Response` | Predok všetkých odpovedí (`ViewResponse`, `JsonResponse`, `RedirectResponse`, `EmptyResponse`). |
| `Framework\Core\Model` | Predok modelov, zabezpečuje ich načítanie, ukladanie a mazanie v databáze. |
| `Framework\Support\LinkGenerator` | Vytvára URL adresy akcií a statických súborov (v pohľadoch premenná `$link`). |
| `Framework\Core\IAuthenticator` | Rozhranie autentifikátora, ktorý overuje a uchováva prihláseného používateľa. |
| `Framework\Core\ErrorHandler` | Zobrazí chybovú stránku (alebo JSON) pri výnimke. |

## Spracovanie žiadosti

Každá žiadosť prechádza súborom `public/index.php`, ktorý vytvorí inštanciu triedy `App` a spustí ju. Ďalší postup znázorňuje nasledujúci diagram:

```mermaid
sequenceDiagram
    participant P as Prehliadač
    participant A as App
    participant R as Router
    participant C as Kontrolér
    participant M as Model
    participant V as Pohľad (ViewResponse)
    P->>A: HTTP žiadosť (?c=post&a=index)
    A->>R: processURL()
    R-->>A: PostController, akcia index
    A->>C: authorize(request, "index")
    alt akcia nie je povolená
        A-->>P: presmerovanie na prihlásenie alebo 403
    else akcia je povolená
        A->>C: index(request)
        C->>M: Post::getAll()
        M-->>C: pole modelov
        C-->>A: $this->html([...]) → ViewResponse
        A->>V: send()
        V-->>P: HTML (pohľad vložený do rozloženia)
    end
```

Ak počas spracovania nastane výnimka, `App` ju zachytí a odovzdá triede na spracovanie chýb, ktorá pošle prehliadaču chybovú stránku (pozri
[Ošetrovanie chýb](23-Ošetrovanie-chýb)).

