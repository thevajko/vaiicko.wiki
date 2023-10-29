# Tvorba zložitejších pohľadov

Pohľad je tá časť frameworku, ktorá slúži na tvorbu používateľského rozhrania aplikácie. Na jej vytvorenie môže používateľ ľubovoľné príkazy z jazyka PHP
a kombinovať ich výsledok s HTML elementami. V pohľadoch je možné používať výrazy, podmienky, cykly, ako aj ostatné príkazy a funkcie PHP. Takisto je možné
vkladať iné PHP skripty príkazmi `include` alebo `require`.

> Dôležité však je, že by sa tomto mieste nemala nachádzať žiadna aplikačná logika, ani komunikácia s modelom za účelom získavania, resp. ukladania dát!

Napríklad chceme v pohľade vytvoriť neočíslovaný zoznam (HTML značka `<ul>`). Ak sa v zozname nebudú nachádzať žiadne dáta, chceme používateľovi zobraziť
správu, že zoznam je prázdny. Dáta pripravíme v kontroléri a pošleme do pohľadu, kde ich zobrazíme.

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

Príslušný pohľad `list.view.php`, ktorý vypíše zoznam, prípadne správu, že zoznam je prázdny, vyzerá takto:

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

Ak by zoznam prišiel prázdny, cyklus `foreach` sa nevykoná a vypíše sa len správa, že v zozname nie sú žiadne položky (stačí v metóde `list()` zmeniť
riadok na `'list ' => []`).

Ako je z kódu vidno, v pohľade je možné používať všetky príkazy a funkcie jazyka PHP.

> Chceme upozorniť na špeciálnu syntax, ktorú jazyk PHP podporuje, a to dvojbodka za jednotlivými príkazmi (napr. if, foreach, atď.). Pri tejto syntaxi je možné
> vynechať písanie zložených zátvoriek, čo značne sprehľadní zdrojový kód pohľadu a zjednoduší hľadanie chýbajúcich zátvoriek.   
