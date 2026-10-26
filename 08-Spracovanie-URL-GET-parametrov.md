# Spracovanie URL GET parametrov

Používateľ môže spolu so žiadosťou poslať v URL adrese aj ďalšie dáta. Tieto dáta (nazývané aj __GET__ parametre) môžu obsahovať doplňujúcu informáciu k
žiadosti. V frameworku sú dostupné v inštancii triedy `Request`, ktorú dostane každá akcia kontroléra ako parameter. Ukážeme si to nasledovnom príklade.

1. Chceme vypísať pozdrav, ktorý používateľ zadá. Vytvoríme metódu `greeting()` v triede `HomeController`:

```php
    public function greeting(Request $request): Response
    {
        // získanie premennej z GET časti žiadosti
        $name = $request->value('name');
        
        return $this->html(
            [
                'name' => $name
            ]
        );
    }
```

> __Poznámka:__ Metóda `value()` vráti hodnotu parametra bez ohľadu na to, či bol poslaný metódou _GET_ alebo _POST_ (ak existujú oba, prednosť má _POST_).
> Ak parameter neexistuje, vráti `null`. Ak potrebujete čítať len _GET_ parametre, použite metódu `get()`, pre _POST_ parametre metódu `post()`.
> Existenciu parametra overíte metódou `hasValue()`.

2. Pohľad `greeting.view.php` vyzerá takto:

```php
<?php

/** @var string|null $name */
?>

<div>
    Ahoj, <?= e($name) ?>
</div>

```

3. Na spustenie celej akcie stačí do prehliadača zadať URL adresu [http://localhost/?a=greeting&name=Peter](http://localhost/?a=greeting&name=Peter). Názov
   parametra sa musí zhodovať s tým, ktorý sa nachádza v URL adrese, v tomto prípade `name`. Ak je parametrov viac, oddeľujú sa znakom `&`.

> __Pozor!__ Nie je dobré v pohľade zobraziť priamo to, čo používateľ poslal v požiadavke. Je potrebné pred zobrazením poslaných dát ich upraviť, aby ste sa vyhli
> možnému XSS útoku. Framework na to poskytuje funkciu `e()`, ktorá je dostupná v každom pohľade, ako je to v príklade vyššie. Funkcia nahradí znaky
> so špeciálnym významom v HTML (`<`, `>`, `&`, `"`, `'`) ich HTML entitami (interne používa PHP funkciu
> [htmlspecialchars()](https://www.php.net/manual/en/function.htmlspecialchars.php)) a hodnotu `null` vypíše ako prázdny reťazec.
> Viac v článku [Bezpečnosť](27-Bezpečnosť).
