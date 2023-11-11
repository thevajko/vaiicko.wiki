# Tvorba zložitejších pohľadov

Pohľad je tá časť frameworku, ktorá slúži na tvorbu používateľského rozhrania aplikácie. Na jeho vytvorenie môže vývojár použiť ľubovoľné príkazy z jazyka PHP
a kombinovať ich výsledok s HTML elementami. V pohľadoch je možné používať výrazy, podmienky, cykly, ako aj ostatné príkazy a funkcie PHP. Takisto je možné
vkladať iné PHP skripty príkazmi `include` alebo `require`.

> __Pozor!__ Dôležité je, aby sa v pohľade nenachádzala žiadna aplikačná logika, ani komunikácia s modelom za účelom získavania, resp. ukladania dát!

Napríklad chcete v pohľade vytvoriť neočíslovaný zoznam (HTML značka `<ul>`). Ak sa v zozname nebudú nachádzať žiadne dáta, chcete používateľovi zobraziť
správu, že zoznam je prázdny. Dáta pripravíte v kontroléri a pošlete do pohľadu, kde ich zobrazíte.

Akcia `list`, napr. umiestnená v kontroléri `Home` bude vyzerať nasledovne:

```php
    public function list(): Response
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

/** @var Array $data */
?>

<?php if (count($data['list']) > 0) : ?>
    <ul>
        <?php foreach ($data['list'] as $item) : ?>
            <li><?= $item ?></li>
        <?php endforeach ?>
    </ul>
<?php else : ?>
    V zozname nie sú žiadne položky.
<?php endif ?>
```

Ak by bol zoznam prázdny, cyklus `foreach` sa nevykoná a vypíše sa len správa, že v zozname nie sú žiadne položky (stačí v metóde `list()` v kontroléri 
zmeniť príslušný riadok na `'list ' => []`).

Ako je vidno z kódu, v pohľade je možné používať všetky príkazy a funkcie jazyka PHP.

> __Poznámka:__ Chceme upozorniť na špeciálnu syntax, ktorú jazyk PHP podporuje, a to je dvojbodka za jednotlivými príkazmi (napr. if, foreach, atď.). Pri 
> tejto syntaxi je možné vynechať písanie zložených zátvoriek, čo sprehľadní zdrojový kód pohľadu a zjednoduší hľadanie chýbajúcich zátvoriek.   
