# Posielanie dát do pohľadu

Nie každý pohľad je tak jednoduchý, že na svoje správne zobrazenie nepotrebuje žiadne dáta. Ak pohľad dáta potrebuje, je úlohou kontroléra ich pripraviť a
poslať príslušnému pohľadu. Celý tento proces si ukážeme na príklade:

1. Vytvorte novú metódu v triede kontroléra, napr. v súbore `App/Controllers/HomeController.php`, vytvorte metódu `hello()`. Dáta, ktoré bude pohľad potrebovať,
   do pohľadu pošleme prostredníctvom parametra metódy `html()`. Metóda bude vyzerať:

```php
    public function hello(Request $request): Response
    {
        return $this->html(
            [
                'name' => 'Patrik'
            ]
        );
    }
```

V tomto príklade posielame do pohľadu asociatívne pole s kľúčom `name` a hodnotou `Patrik`.

2. V súbore pohľadu `hello.view.php` je každý prvok poslaného poľa dostupný ako samostatná premenná, ktorej názov zodpovedá kľúču v poli. V našom prípade
   teda premenná `$name`, ktorú viete bežným spôsobom v pohľade použiť:

```php
<?php

/** @var string $name */
?>

<div>
    Ahoj, <?= e($name) ?>
</div>
```

Funkcia `e()` hodnotu bezpečne ošetrí pred vypísaním do HTML. Prečo je to dôležité, sa dozviete nižšie v časti
[Bezpečný výpis dát funkciou e()](#bezpečný-výpis-dát-funkciou-e).

> __Poznámka:__ Všimnite si dokumentačný komentár `/** @var string $name */`, ktorý nie je nevyhnutne nutné v súbore používať, na druhej strane jeho použitím sa
> vyhneme podčiarknutiu premennej `$name` v niektorých vývojových prostrediach, keďže premenná je v danom súbore neznáma.

> __Pozor!__ V každom pohľade sú automaticky dostupné premenné `$user`, `$link` a `$view`. Ak do pohľadu pošlete dáta s rovnakým kľúčom (napr. `'user'`),
> framework ich ignoruje. Pre vlastné dáta preto tieto názvy nepoužívajte.

3. Nakoniec stačí spustiť akciu zadaním URL adresy: [http://localhost/?a=hello](http://localhost/?a=hello).

## Posielanie viacerých hodnôt a objektov

Do pohľadu môžete poslať ľubovoľný počet hodnôt ľubovoľného typu: čísla, reťazce, polia, ale aj objekty, napr. modely načítané z databázy. Každý
prvok poľa bude v pohľade dostupný ako samostatná premenná:

```php
    public function detail(Request $request): Response
    {
        $post = Post::getOne((int)$request->value('id'));
        if ($post === null) {
            throw new HttpException(404);
        }

        return $this->html([
            'post' => $post,
            'comments' => $post->getAllRelated(Comment::class),
            'canEdit' => $this->user->isLoggedIn(),
        ]);
    }
```

V pohľade sú potom dostupné premenné `$post`, `$comments` a `$canEdit`. Pri objektoch v pohľade volajte ich _get_ metódy:

```php
<?php

/** @var \App\Models\Post $post */
/** @var \App\Models\Comment[] $comments */
/** @var bool $canEdit */
?>

<p><?= e($post->getText()) ?></p>
<p>Počet komentárov: <?= count($comments) ?></p>
```

### Funkcia compact()

Často sa stáva, že hodnoty, ktoré chcete poslať do pohľadu, už máte v kontroléri uložené v premenných, a v pohľade ich chcete použiť pod rovnakými
názvami. Namiesto ručného vytvárania poľa `['post' => $post, 'comments' => $comments]` môžete použiť PHP funkciu
[compact()](https://www.php.net/manual/en/function.compact.php). Funkcia dostane __názvy__ premenných (ako reťazce, bez znaku `$`) a vytvorí z nich
asociatívne pole, v ktorom sú kľúčmi názvy premenných a hodnotami ich obsah:

```php
    public function detail(Request $request): Response
    {
        $post = Post::getOne((int)$request->value('id'));
        if ($post === null) {
            throw new HttpException(404);
        }
        $comments = $post->getAllRelated(Comment::class);

        return $this->html(compact('post', 'comments'));
        // rovnaké ako: return $this->html(['post' => $post, 'comments' => $comments]);
    }
```

Funkciu `compact()` používa aj vzorový kontrolér `AuthController` frameworku: `return $this->html(compact("message"));`.

> __Pozor!__ Názvy premenných v `compact()` píšte bez znaku `$` a presne tak, ako sa premenné volajú. Ak premenná s daným názvom neexistuje (napr.
> preklep `compact('post', 'coments')`), PHP vypíše varovanie, ktoré framework zmení na chybu _500_. Premenná musí existovať aj vtedy, ak je
> definovaná len v niektorej vetve podmienky, preto ju na začiatku akcie inicializujte, napr. `$errors = [];`.

> __Poznámka:__ Opačnou funkciou ku `compact()` je funkcia `extract()`, ktorá z prvkov poľa vytvorí premenné. Práve tú používa framework, keď
> sprístupňuje dáta v pohľade, preto je každý prvok poľa v pohľade samostatnou premennou.

## Bezpečný výpis dát funkciou e()

Ak by ste v pohľade vypísali hodnotu priamo (`<?= $name ?>`) a obsahovala by text, ktorý zadal používateľ, mohol by do stránky vložiť vlastný HTML kód
alebo JavaScript. Ak by napr. parameter `name` mal hodnotu `<script>alert('XSS')</script>`, prehliadač by skript spustil. Tento útok sa nazýva
_XSS_ (_Cross-Site Scripting_).

Preto framework poskytuje funkciu `e()`, ktorá je dostupná v každom pohľade (aj v rozloženiach a v celej aplikácii). Funkcia nahradí znaky so
špeciálnym významom v HTML ich HTML entitami, takže ich prehliadač zobrazí ako obyčajný text:

| Znak | Nahradí sa |
|---|---|
| `<` | `&lt;` |
| `>` | `&gt;` |
| `&` | `&amp;` |
| `"` | `&quot;` |
| `'` | `&apos;` |

Hodnotu `null` funkcia vypíše ako prázdny reťazec a čísla prevedie na text, nie je preto potrebné písať napr. `e($title ?? '')`.

Funkciu `e()` použite pri výpise:

* __textu medzi značkami__: `<p><?= e($post->getText()) ?></p>`,
* __hodnoty atribútu__ (vždy v úvodzovkách): `<input type="text" name="title" value="<?= e($title) ?>">`,
* __obsahu značky `<textarea>`__: `<textarea name="text"><?= e($text) ?></textarea>`.

Ak chcete zachovať zalomenia riadkov z viacriadkového textu, najskôr text ošetrite a až potom zalomenia nahraďte značkou `<br>`:
`<?= nl2br(e($post->getText())) ?>`.

> __Pozor!__ Používajte `e()` pri každom výpise dát, ktoré pochádzajú od používateľa, a to aj vtedy, ak sú uložené v databáze. Najjednoduchšie je
> zvyknúť si ošetrovať všetky vypisované hodnoty. Výnimkou je HTML kód, ktorý zámerne vytvorila aplikácia (napr. premenná `$contentHTML`
> v rozložení) a URL adresy vytvorené metódami `$link->url()` a `$link->asset()`.

> __Poznámka:__ Funkcia `e()` interne volá PHP funkciu [htmlspecialchars()](https://www.php.net/manual/en/function.htmlspecialchars.php) s kódovaním
> UTF-8 a ošetrením oboch typov úvodzoviek. Situácie, v ktorých `e()` nestačí (napr. URL adresa zadaná používateľom), sú popísané v článku
> [Bezpečnosť](27-Bezpečnosť).
