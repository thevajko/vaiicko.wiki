# Rozloženie celej stránky

Samotný pohľad neobsahuje zdrojový kód celej HTML stránky, ale len jej časti. Chýbajú tam napr. elementy `<html>` alebo `<head>`. Je to preto, že väčšina
webových aplikácií má pevne definovaný dizajn (prípadne niekoľko dizajnov, napr. iný pre stránky dostupné bez prihlásenia a iný pre administrátorskú časť). Bolo
by preto zbytočné, aby sa v každom pohľade opakoval celý HTML kód stránky.

Rozloženie stránky (_layout_) sa nachádza v súbore s koncovkou `.layout.view.php` v adresári `App/Views/Layouts`. Týchto súborov môže byť viac, preto v
konfigurácii je potrebné uviesť, ktoré rozloženie je základné a použije sa, ak pohľad nenastaví iné rozloženie. Konfiguračná konštanta `ROOT_LAYOUT` v súbore
`App/Configuration.php` je štandardne nastavená na `root` a preto framework používa rozloženie `root.layout.view.php`. V tomto rozložení sa nachádza
aj sekcia `<head>`, kde sa importuje Bootstrap CSS framework, alebo menu, ktoré je možné vidieť na úvodnej stránke frameworku.

Obsah pohľadu do rozloženia framework vkladá cez premennú `$contentHTML`:

```php
<div class="container-fluid mt-3">
    <div class="web-content">
        <?= $contentHTML ?>
    </div>
</div>
```

> __Poznámka:__ V rozložení sú okrem premennej `$contentHTML` dostupné len premenné `$user` a `$link`. Dáta, ktoré kontrolér poslal do pohľadu, v rozložení
> dostupné nie sú.

## Zmena rozloženia

Ak by pohľad vyžadoval použitie iného rozloženia, je možné ho špecifikovať priamo v príslušnom pohľade. Napr. stránky s prihlasovaním nepotrebujú, aby na nich
bolo aj menu, preto majú vlastné rozloženie definované v súbore `auth.layout.view.php`. Pohľad preto zmenu rozloženia nastaví pomocou metódy `setLayout()`
objektu `$view`, ktorý je dostupný v každom pohľade (pozri napr. pohľad `login.view.php` v adresári `App/Views/Auth/`).

```php
<?php

/** @var \Framework\Support\View $view */

$view->setLayout('auth');
?>
```

Ak pohľad nemá byť vložený do žiadneho rozloženia (napr. pohľad zobrazujúci chyby), stačí zavolať `$view->setLayout(null);`.

Pri odosielaní odpovede sa do rozloženia stránky vloží pohľad a celý kompletný súbor HTML sa pošle používateľovi.

## Vytvorenie vlastného rozloženia

Vlastné rozloženie vytvoríte tak, že v adresári `App/Views/Layouts` vytvoríte nový súbor, napr. `admin.layout.view.php`. Najjednoduchšie je skopírovať
existujúce rozloženie `root.layout.view.php` a upraviť ho. Rozloženie musí obsahovať celú HTML stránku a na mieste, kde sa má zobraziť obsah pohľadu,
vypísať premennú `$contentHTML`:

```php
<?php

/** @var string $contentHTML */
/** @var \Framework\Auth\AppUser $user */
/** @var \Framework\Support\LinkGenerator $link */
?>
<!DOCTYPE html>
<html lang="sk">
<head>
    <meta charset="UTF-8">
    <title><?= App\Configuration::APP_NAME ?> - administrácia</title>
    <link rel="stylesheet" href="<?= $link->asset('css/styl.css') ?>">
</head>
<body>
<nav>...menu administrácie...</nav>
<main>
    <?= $contentHTML ?>
</main>
</body>
</html>
```

> __Pozor!__ Ak máte v aplikácii zapnutú ochranu _Content Security Policy_ (konštanta `CONTENT_SECURITY_POLICY`) a v rozložení načítavate skripty,
> štýly alebo fonty z iného servera ako `cdn.jsdelivr.net` (napr. Google Fonts), musíte tento server v pravidlách povoliť, inak ich prehliadač
> zablokuje. Pozri [Bezpečnosť](27-Bezpečnosť).

Pohľady, ktoré majú toto rozloženie použiť, ho nastavia volaním `$view->setLayout('admin');`. Ak chcete nové rozloženie použiť ako predvolené pre všetky
pohľady, zmeňte konštantu `ROOT_LAYOUT` v konfigurácii.

> __Pozor!__ Rozloženie nemá prístup k dátam, ktoré kontrolér poslal do pohľadu. Nie je preto možné napr. nastaviť titulok stránky (`<title>`) z akcie
> kontroléra. Ak potrebujete, aby sa niektorá časť rozloženia menila, vytvorte pre ňu samostatné rozloženie.

