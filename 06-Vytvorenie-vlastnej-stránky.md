# Vytvorenie vlastnej stránky

## Vytvorenie stránky s použitím existujúceho kontroléra

Ak chcete pridať vlastnú stránku do svojho projektu, môžete vytvoriť novú akciu v rámci existujúceho kontroléra. Postup je nasledovný:

1. Vytvorte novú metódu v triede kontroléra, napr. v súbore `App/Controllers/HomeController.php` vytvorte metódu `myPage()`.

```php
public function myPage(Request $request): Response
{
    return $this->html();
}
```

> __Pozor!__ Nezabudnite, že každá metóda, ktorá je akciou, musí byť verejná (`public`), ako parameter dostane inštanciu triedy `Request` a musí vracať
> návratovú hodnotu typu `Response`!

2. Na zobrazenie nejakého obsahu ako odpovede pre používateľa, vytvorte pohľad `myPage.view.php` v adresári `App/Views/Home/`. Pozor na správne uvedenie veľkých
   a malých písmen v názvoch súborov. Obsah súboru môže vyzerať takto:

```php
<h1>
    Hello World!
</h1>
```

> __Pozor!__ V OS Windows Vám pomenovanie súborov bude fungovať bez ohľadu na správne uvedenie veľkých a malých písmen, ale v OS Linux (aj v _Docker_
> kontajneri) pri nepresne uvedenom názve sa súbor nenájde!

3. Do okna prehliadača napíšte URL adresu [http://localhost/?c=Home&a=myPage](http://localhost/?c=Home&a=myPage) a uvidíte výsledok. Kedže `Home` kontrolér sa
   nemusí uvádzať (ak nie je definovaný parameter `c`, použije sa `Home`), je možné URL adresu skrátiť
   na [http://localhost/?a=myPage](http://localhost/?a=myPage). Vaša prvá stránka je hotová!

## Vytvorenie stránky s novým kontrolérom

1. Ak chcete použiť vlastný nový kontrolér, musíte ho najskôr vytvoriť. Všetky kontroléry sa musia nachádzať v adresári `App/Controllers/` a v mennom priestore
   `App\Controllers`. Nazvite ho napr. `MyFirstController` (súbor `App/Controllers/MyFirstController.php`). Nezabudnite, že všetky kontroléry musia byť
   potomkom triedy `Framework\Core\BaseController` a musia implementovať akciu `index()`.

2. V novom kontroléri vytvorte metódu `myPage()`. Celý kód triedy kontroléra môže vyzerať takto:

```php
<?php

namespace App\Controllers;

use Framework\Core\BaseController;
use Framework\Http\Request;
use Framework\Http\Responses\Response;

class MyFirstController extends BaseController
{
    public function index(Request $request): Response
    {
        return $this->html();
    }

    public function myPage(Request $request): Response
    {
        return $this->html();
    }
}
```

3. Vytvorte pohľad `myPage.view.php` v adresári `App/Views/MyFirst/`. Obsah súboru môže byť rovnaký ako v predchádzajúcom príklade.

4. Do okna prehliadača napíšte URL adresu [http://localhost/?c=MyFirst&a=myPage](http://localhost/?c=MyFirst&a=myPage) a uvidíte výsledok.

> __Pozor!__ Framework zmení na veľké len prvé písmeno parametra `c`. Adresa `?c=myFirst` preto bude fungovať, ale `?c=myfirst` skončí chybou
> _404 - Not Found_, pretože by sa hľadal súbor `MyfirstController.php`.

> __Pozor!__ Kontrolér nesmie nič vypisovať priamo (napr. príkazmi `echo`, `print_r` alebo `var_dump`). Všetok výstup musí ísť cez odpoveď, ktorú akcia
> vráti. Ak kontrolér niečo vypíše, framework zobrazí chybu „It is not allowed to send any output (e.g. echo) from the controller.“ Ako hľadať chyby
> bez výpisov z kontroléra, sa dozviete v článku [Ladenie aplikácie](24-Ladenie-aplikácie).

> __Poznámka:__ Predok `BaseController` štandardne povoľuje spustenie všetkých akcií všetkým používateľom. Ak majú byť niektoré akcie dostupné len
> prihláseným používateľom, prekryte v kontroléri metódu `authorize()` (pozri [Autentifikácia](25-Autentifikácia)).
