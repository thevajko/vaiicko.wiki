# Vytváranie URL adries

V aplikácii často potrebujeme vytvárať odkazy, ktoré napr. vytvárajú navigáciu v rámci aplikácie, alebo presmerujú používateľa na inú adresu. Adresu môžeme
vytvoriť tak, ako sme si ukazovali v predchádzajúcich príkladoch, poskladaním mena kontroléra a akcie, prípadne pripojením ďalších URL parametrov, ktoré sa majú
pripojiť k žiadosti používateľa. Existuje však jednoduchší a pohodlnejší spôsob vytvárania URl adries.

Chceli by sme napr. vytvoriť odkaz, ktorý používateľa po kliknutí vráti úvodnú stránku frameworku.

Pohľad môže obsahovať nasledovný HTML kód:

```php
<?php

/** @var \App\Core\LinkGenerator $link */
?>
<h1>
    Hello World!
</h1>
<a href="<?= $link->url("home.index") ?>">Návrat na hlavnú stránku</a>
```

> Dokumentačný komentár `/** @var \App\Core\LinkGenerator $link */` slúži na to, aby vývojové prostredie nepovažovalo premennú `$link` za neznámu premennú a
> bolo schopné dopĺňať názvy jej metód a ich parametrov.

Premenná `$link` je automaticky dostupná v každom pohľade. Obsahuje metódu `url()`, ktorá za nás zostaví príslušnú URL adresu. Parameter `$destination` tejto
metódy má jednoduchú syntax. Napr. ak sa chceme dostať na URL adresu [http://localhost/?c=home&a=index](http://localhost/?c=home&a=index), stačí v parametri
vytvoriť reťazec `"home.index"`, kde časť pred bodkou zodpovedá názvu kontroléra a časť za bodkou zodpovedá názvu akcie.

Ak by sme napr. potrebovali pridať k odkazu aj nejaké GET parametre, volanie metódy by vyzeralo:

```php
<a href="<?= $link->url("home.greeting", ["name" => "Patrik"]) ?>">Pozdrav Patrika</a>
```

Ak potrebujeme vytvárať URL adresy v kontroléri, použijeme rovnakú metódu `url()` triedy `LinkGenerator`. Pre uľahčenie práce vývojára, priamo v
kontroléri je dostupné pomocné metóda `url()`. Jej použitie si ukážeme v [článku o presmerovaní akcie](08-Presmerovanie-akcie.md).

Kompletný popis parametrov metódy `url()` je možné nájsť v __PHPdoc__ dokumentácii k triede `LinkGenerator`. 