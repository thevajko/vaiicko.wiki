# Session a cookies

Protokol HTTP je bezstavový, každá žiadosť je spracovaná samostatne a aplikácia si medzi žiadosťami nič nepamätá. Ak potrebujete uchovať nejaké údaje
o používateľovi medzi jednotlivými žiadosťami (napr. obsah nákupného košíka, oznámenie po presmerovaní, nastavenia), môžete použiť _session_ alebo _cookies_.

* __Session__ – údaje sú uložené na serveri, prehliadač má len identifikátor session (v cookie). Používateľ ich nemôže čítať ani meniť. Zaniknú po
  zatvorení prehliadača, po odhlásení alebo po čase nečinnosti.
* __Cookies__ – údaje sú uložené v prehliadači a posielajú sa na server s každou žiadosťou. Používateľ ich môže čítať aj meniť. Môžu mať dlhú platnosť.

## Session

Objekt na prácu so _session_ získate v kontroléri volaním `$this->app->getSession()`. Ponúka tieto metódy:

| Metóda | Význam |
|---|---|
| `set($kľúč, $hodnota)` | Uloží hodnotu (aj pole alebo objekt). |
| `get($kľúč, $predvolená = null)` | Vráti uloženú hodnotu, alebo predvolenú hodnotu, ak kľúč neexistuje. |
| `hasKey($kľúč)` | Zistí, či je hodnota uložená. |
| `remove($kľúč)` | Odstráni hodnotu. |
| `clear()` | Odstráni všetky hodnoty. |
| `destroy()` | Zruší celú session (používa sa pri odhlásení). |

Príklad: nákupný košík, do ktorého sa ukladajú identifikátory produktov a ich počet:

```php
    public function addToCart(Request $request): Response
    {
        $productId = (int)$request->value('id');
        $session = $this->app->getSession();

        $cart = $session->get('cart', []);
        $cart[$productId] = ($cart[$productId] ?? 0) + 1;
        $session->set('cart', $cart);

        return $this->redirect($this->url('cart.index'));
    }
```

> __Pozor!__ V pohľadoch _session_ dostupná nie je. Údaje, ktoré potrebujete zobraziť, načítajte v kontroléri a pošlite ich do pohľadu.

> __Pozor!__ Pri odhlásení používateľa sa celá _session_ zruší, takže sa stratia všetky údaje v nej uložené (napr. aj obsah košíka). Kľúč, ktorý
> framework používa na uloženie prihláseného používateľa (konštanta `IDENTITY_SESSION_KEY`), nepoužívajte na iné účely.

## Oznámenia po presmerovaní (flash správy)

Po uložení formulára sa používateľ presmeruje na inú stránku (pozri [Spracovanie formulárov](20-Spracovanie-formulárov)). Ak mu tam chcete zobraziť správu
„Príspevok bol uložený“, uložte ju pred presmerovaním do _session_ a v cieľovej akcii ju prečítajte a hneď zmažte, aby sa zobrazila len raz:

```php
    public function save(Request $request): Response
    {
        // ... uloženie príspevku ...
        $this->app->getSession()->set('flash', 'Príspevok bol uložený.');
        return $this->redirect($this->url('post.index'));
    }

    public function index(Request $request): Response
    {
        $session = $this->app->getSession();
        $flash = $session->get('flash');
        $session->remove('flash');

        return $this->html([
            'posts' => Post::getAll(),
            'flash' => $flash,
        ]);
    }
```

V pohľade:

```php
<?php /** @var string|null $flash */ ?>

<?php if ($flash !== null) : ?>
    <div class="alert alert-success"><?= e($flash) ?></div>
<?php endif ?>
```

## Cookies

Hodnotu cookie prečítate metódou `$request->cookie('názov')` (vráti `null`, ak cookie neexistuje). Cookie nastavíte metódou `setCookie()` objektu odpovede,
ktorú akcia vracia. Parametre metódy sú rovnaké ako pri PHP funkcii [setcookie()](https://www.php.net/manual/en/function.setcookie.php):

```php
    public function setTheme(Request $request): Response
    {
        $theme = $request->value('theme') === 'dark' ? 'dark' : 'light';

        $response = $this->redirect($this->url('home.index'));
        $response->setCookie('theme', $theme, time() + 365 * 24 * 60 * 60, '/'); // platnosť 1 rok
        return $response;
    }

    public function index(Request $request): Response
    {
        return $this->html(['theme' => $request->cookie('theme') ?? 'light']);
    }
```

Cookie zmažete tak, že ju nastavíte s časom platnosti v minulosti, napr. `$response->setCookie('theme', '', time() - 3600, '/');`.

> __Pozor!__ Hodnotu cookie môže používateľ ľubovoľne zmeniť. Neukladajte do nej preto nič, čomu musí aplikácia dôverovať (napr. identifikátor
> prihláseného používateľa alebo jeho rolu), a jej hodnotu vždy kontrolujte rovnako ako ostatné vstupy od používateľa.
