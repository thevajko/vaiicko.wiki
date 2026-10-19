# Vytváranie URL adries

V aplikácii často potrebujete vytvárať odkazy, ktoré napr. vytvárajú navigáciu v rámci aplikácie, alebo presmerujú používateľa na inú adresu. Adresu môžete
vytvoriť tak ako v predchádzajúcich príkladoch, poskladaním mena kontroléra a akcie, prípadne pripojením ďalších URL parametrov, ktoré sa majú pripojiť k
žiadosti používateľa. Existuje však jednoduchší a pohodlnejší spôsob vytvárania URL adries.

Chceli by ste napr. vytvoriť odkaz, ktorý používateľa po kliknutí vráti úvodnú stránku frameworku.

Pohľad môže obsahovať nasledovný HTML kód:

```php
<?php

/** @var \Framework\Support\LinkGenerator $link */
?>
<h1>
    Hello World!
</h1>
<a href="<?= $link->url("home.index") ?>">Návrat na hlavnú stránku</a>
```

> __Poznámka:__ Dokumentačný komentár `/** @var \Framework\Support\LinkGenerator $link */` slúži na to, aby vývojové prostredie nepovažovalo premennú `$link`
> za neznámu premennú a bolo schopné dopĺňať názvy jej metód a ich parametrov.

Premenná `$link` je automaticky dostupná v každom pohľade. Objekt `LinkGenerator` obsahuje metódu `url()`, ktorá za vás zostaví príslušnú URL adresu.
Parameter `$destination` tejto metódy má jednoduchú syntax. Napr. ak sa chcete dostať na akciu `index` kontroléra `Home`, stačí ako parameter poslať reťazec
`"home.index"`, kde časť pred bodkou zodpovedá názvu kontroléra a časť za bodkou zodpovedá názvu akcie. Výsledkom bude adresa `?c=home` (akcia `index` sa
v adrese neuvádza, pretože je predvolená). Ak reťazec neobsahuje bodku, považuje sa za názov akcie v aktuálnom kontroléri, napr. `$link->url("contact")`.

Ak by ste napr. potrebovali pridať k odkazu aj nejaké GET parametre, volanie metódy by vyzeralo:

```php
<a href="<?= $link->url("home.greeting", ["name" => "Patrik"]) ?>">Pozdrav Patrika</a>
```

Ak metóde `url()` pošlete namiesto reťazca len pole parametrov, vytvorí sa odkaz na aktuálnu akciu s danými parametrami, napr. `$link->url(["page" => 2])`.
Tretím parametrom (`$absolute`) si môžete vyžiadať absolútnu URL adresu (aj s protokolom a názvom servera) a štvrtým (`$appendParameters`) pripojiť
všetky GET parametre aktuálnej žiadosti.

## Odkazy na statické súbory

Na vytváranie odkazov na súbory v adresári `public` (obrázky, CSS, JavaScript) slúži metóda `asset()`. Adresa bude správna aj vtedy, ak aplikácia
nebeží v koreňovom adresári web servera:

```php
<link rel="stylesheet" href="<?= $link->asset('css/styl.css') ?>">
<img src="<?= $link->asset('images/vaiicko_logo.png') ?>" alt="Logo">
```

## URL adresy v kontroléri

Ak potrebujete vytvárať URL adresy v kontroléri, použijete rovnakú metódu `url()` triedy `LinkGenerator`. Pre uľahčenie práce vývojára, priamo v kontroléri
je dostupná pomocná metóda `url()` s rovnakými parametrami. Jej použitie si ukážeme v článku [Presmerovanie akcie](08-Presmerovanie-akcie).

Kompletný popis parametrov metódy `url()` je možné nájsť v __PHPDoc__ dokumentácii triedy `Framework\Support\LinkGenerator`.
