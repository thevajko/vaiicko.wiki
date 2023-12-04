# Spracovanie URL GET parametrov

Používateľ môže spolu so žiadosťou poslať v URL adrese aj ďalšie dáta. Tieto dáta (nazývané aj __GET__ parametre) môžu obsahovať doplňujúcu informáciu k
žiadosti. V frameworku sú dostupné v inštancii triedy `Request`, ktorá je dostupná v kontroléri. Ukážeme si to nasledovnom príklade.

1. Chceme vypísať pozdrav, ktorý používateľ zadá. Vytvoríme metódu `greeting()` v triede `HomeController`:

```php
    public function greeting(): Response
    {
        // získanie premennej z GET časti žiadosti
        $name = $this->request()->getValue('name');
        
        return $this->html(
            [
                'name' => $name
            ]
        );
    }
```

2. Pohľad `greeting.view.php` vyzerá takto:

```php
<?php

/** @var Array $data */
?>

<div>
    Ahoj, <?= $data['name'] ?>
</div>

```

3. Na spustenie celej akcie stačí do prehliadača zadať URL adresu [http://localhost/?a=greeting&name=Peter](http://localhost/?a=greeting&name=Peter). Názov
   parametra sa musí zhodovať s tým, ktorý sa nachádza v URL adrese, v tomto prípade `name`. Ak je parametrov viac, oddeľujú sa znakom `&`.

> __Pozor!__ Nie je dobré v pohľade zobraziť priamo to, čo používateľ poslal v požiadavke. Je vhodné pre zobrazením poslaných dát ich upraviť, aby ste sa vyhli
> možnému XSS útoku. Vo väčšine prípadov na to stačí použiť PHP funkciu [htmlspecialchars()](https://www.php.net/manual/en/function.htmlspecialchars.php) alebo [strip_tags()](https://www.php.net/manual/en/function.strip-tags.php).  