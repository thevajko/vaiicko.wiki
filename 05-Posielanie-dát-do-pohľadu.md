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
    Ahoj, <?= $name ?>
</div>
```

> __Poznámka:__ Všimnite si dokumentačný komentár `/** @var string $name */`, ktorý nie je nevyhnutne nutné v súbore používať, na druhej strane jeho použitím sa
> vyhneme podčiarknutiu premennej `$name` v niektorých vývojových prostrediach, keďže premenná je v danom súbore neznáma.

> __Pozor!__ V každom pohľade sú automaticky dostupné premenné `$user`, `$link` a `$view`. Ak do pohľadu pošlete dáta s rovnakým kľúčom (napr. `'user'`),
> framework ich ignoruje. Pre vlastné dáta preto tieto názvy nepoužívajte.

3. Nakoniec stačí spustiť akciu zadaním URL adresy: [http://localhost/?a=hello](http://localhost/?a=hello).
