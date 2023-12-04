# Posielanie dát do pohľadu

Nie každý pohľad je tak jednoduchý, že na svoje správne zobrazenie nepotrebuje žiadne dáta. Ak pohľad dáta potrebuje, je úlohou kontroléra ich pripraviť a
poslať príslušnému pohľadu. Celý tento proces si ukážeme na príklade:

1. Vytvorte novú metódu v triede kontroléra, napr. v súbore `App\Controllers\HomeController.php`, vytvorte metódu `hello()`. Dáta, ktoré bude pohľad potrebovať,
   do pohľadu pošleme prostredníctvom parametra metódy `html()`. Metóda bude vyzerať:

```php
    public function hello(): Response
    {
        return $this->html(
            [
                'name' => 'Patrik'
            ]
        );
    }
```

V tomto príklade posielame do pohľadu asociatívne pole s kľúčom `name` a hodnotou `Patrik`.

2. V súbore pohľadu `hello.view.php` sú dáta pripravené kontrolérom dostupné v premennej `$data`, ktorú viete bežným spôsobom v pohľade použiť:

```php
<?php

/** @var array $data */
?>

<div>
    Ahoj, <?= $data['name'] ?>
</div>
```

> __Poznámka:__ Všimnite si dokumentačný komentár `/** @var array $data */`, ktorý nie je nevyhnutne nutné v súbore používať, na druhej strane jej použitím sa
> vyhneme podčiarknutiu premennej `$data` v niektorých vývojových prostrediach, keďže premenná je v danom súbore neznáma.

3. Nakoniec stačí spustiť akciu zadaním URL adresy: [http://localhost/?a=hello](http://localhost/?a=hello).