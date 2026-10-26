# Tvorba zložitejších pohľadov

Pohľad je tá časť frameworku, ktorá slúži na tvorbu používateľského rozhrania aplikácie. Na jeho vytvorenie môže vývojár použiť ľubovoľné príkazy z jazyka PHP
a kombinovať ich výsledok s HTML elementami. V pohľadoch je možné používať výrazy, podmienky, cykly, ako aj ostatné príkazy a funkcie PHP. Takisto je možné
vkladať iné PHP skripty príkazmi `include` alebo `require`.

> __Pozor!__ Dôležité je, aby sa v pohľade nenachádzala žiadna aplikačná logika, ani komunikácia s modelom za účelom získavania, resp. ukladania dát!

Napríklad chcete v pohľade vytvoriť neočíslovaný zoznam (HTML značka `<ul>`). Ak sa v zozname nebudú nachádzať žiadne dáta, chcete používateľovi zobraziť
správu, že zoznam je prázdny. Dáta pripravíte v kontroléri a pošlete do pohľadu, kde ich zobrazíte.

Akcia `list`, napr. umiestnená v kontroléri `Home` bude vyzerať nasledovne:

```php
    public function list(Request $request): Response
    {
        return $this->html(
            [
                'list' => ['Peter', 'Zuzana', 'Ján', 'Eduard', 'Petra', 'Jozef', 'Adam', 'Zdena']
            ]
        );
    }
```

Príslušný pohľad `list.view.php`, ktorý vypíše zoznam, alebo správu, že zoznam je prázdny, vyzerá takto:

```php
<?php

/** @var array $list */
?>

<?php if (count($list) > 0) : ?>
    <ul>
        <?php foreach ($list as $item) : ?>
            <li><?= $item ?></li>
        <?php endforeach ?>
    </ul>
<?php else : ?>
    V zozname nie sú žiadne položky.
<?php endif ?>
```

Ak by bol zoznam prázdny, cyklus `foreach` sa nevykoná a vypíše sa len správa, že v zozname nie sú žiadne položky (stačí v metóde `list()` v kontroléri 
zmeniť príslušný riadok na `'list' => []`).

Ako je vidno z kódu, v pohľade je možné používať všetky príkazy a funkcie jazyka PHP.

> __Poznámka:__ Chceme upozorniť na špeciálnu syntax, ktorú jazyk PHP podporuje, a to je dvojbodka za jednotlivými príkazmi (napr. if, foreach, atď.). Pri 
> tejto syntaxi je možné vynechať písanie zložených zátvoriek, čo sprehľadní zdrojový kód pohľadu a zjednoduší hľadanie chýbajúcich zátvoriek.   

## Použitie iného pohľadu

Ak nechcete použiť pohľad, ktorý zodpovedá názvu akcie, môžete jeho názov uviesť ako druhý parameter metódy `html()`. Pohľad sa hľadá v adresári
aktuálneho kontroléra, napr. nasledovné volanie v kontroléri `Home` použije pohľad `App/Views/Home/list.view.php`:

```php
return $this->html(['list' => []], 'list');
```

## Zobrazenie zoznamu modelov

Najčastejšie budete v pohľade zobrazovať modely načítané z databázy. Akcia kontroléra `PostController`:

```php
    public function index(Request $request): Response
    {
        return $this->html(['posts' => Post::getAll(orderBy: '`id` desc')]);
    }
```

Pohľad `App/Views/Post/index.view.php`:

```php
<?php

/** @var \App\Models\Post[] $posts */
/** @var \Framework\Support\LinkGenerator $link */
?>

<?php foreach ($posts as $post) : ?>
    <div class="card mb-2">
        <div class="card-body">
            <?= e($post->getText()) ?>
            <a href="<?= $link->url('post.edit', ['id' => $post->getId()]) ?>">Upraviť</a>
        </div>
    </div>
<?php endforeach ?>
```

## Opakovane použiteľné časti pohľadov

Ak sa rovnaká časť HTML kódu opakuje vo viacerých pohľadoch (napr. karta príspevku, stránkovanie, formulár), môžete ju presunúť do samostatného súboru
a vložiť ho príkazom `require`. Vložený súbor má prístup ku všetkým premenným pohľadu, ktorý ho vložil (aj k `$link` a `$user`). Súbory, ktoré nie sú
samostatnými pohľadmi, je vhodné pomenovať s podčiarnikom na začiatku, napr. `App/Views/Post/_card.php`:

```php
<?php

/** @var \App\Models\Post $post */
?>
<div class="card mb-2">
    <div class="card-body"><?= e($post->getText()) ?></div>
</div>
```

V pohľade ho potom použijete takto (premenná `$post` je v cykle nastavená na aktuálny príspevok):

```php
<?php foreach ($posts as $post) : ?>
    <?php require __DIR__ . '/_card.php' ?>
<?php endforeach ?>
```

Časti spoločné pre viacero kontrolérov môžete umiestniť napr. do adresára `App/Views/_Shared` a vložiť ich príkazom
`require __DIR__ . '/../_Shared/pagination.php'`.

## Formátovanie dát

Formátovanie údajov na zobrazenie je jediná logika, ktorá do pohľadu patrí. Napríklad:

```php
<?= date('j. n. Y H:i', strtotime($post->getCreatedAt())) ?>   <!-- dátum z DB (2024-03-15 14:30:00) ako 15. 3. 2024 14:30 -->
<?= number_format($product->getPrice(), 2, ',', ' ') ?> €      <!-- 1234.5 ako 1 234,50 € -->
<?= nl2br(e($post->getText())) ?>               <!-- zachovanie zalomení riadkov z textového poľa -->
```

Ak rovnaké formátovanie používate na viacerých miestach, vytvorte si pomocnú triedu (pozri [Štruktúra projektu a konvencie](03-Štruktúra-projektu-a-konvencie)).

> __Pozor!__ Všetky texty, ktoré pochádzajú od používateľa (aj tie uložené v databáze), vypisujte cez funkciu `e()`. Viac v článku
> [Bezpečnosť](27-Bezpečnosť).
