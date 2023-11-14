# Vytvorenie vlastnej stránky

## Vytvorenie stránky s použitím existujúceho kontroléra

Ak chcete pridať vlastnú stránku do svojho projektu, môžete vytvoriť novú akciu v rámci existujúceho kontroléra. Postup je nasledovný:

1. Vytvorte novú metódu v triede kontroléra, napr. v súbore `App\Controllers\HomeController.php` vytvorte metódu `myPage()`.

```php
public function myPage(): Response
{
    return $this->html();
}
```

> __Pozor!__ Nezabudnite, že každá metóda, ktorá je akciou, musí vracať návratovú hodnotu typu `Response`!

2. Na zobrazenie nejakého obsahu ako odpovede pre používateľa, vytvorte pohľad `myPage.view.php` v adresári `App\Views\Home\`. Pozor na správne uvedenie veľkých
   a malých písmen v názvoch súborov. Obsah súboru môže vyzerať takto:

```php
<h1>
    Hello World!
</h1>
```

> __Pozor!__ V OS Windows Vám pomenovanie súborov bude fungovať bez ohľadu na správne uvedenie veľkých a malých písmen, ale v OS Linux pri nepresne uvedenom názve
> sa súbor nenájde!

3. Do okna prehliadača napíšte URL adresu [http://localhost/?c=Home&a=myPage](http://localhost/?c=Home&a=myPage) a uvidíte výsledok. Kedže `Home` kontrolér sa
   nemusí uvádzať (ak nie je definovaný parameter `c`, použije sa `Home`), je možné URL adresu skrátiť
   na [http://localhost/?a=myPage](http://localhost/?&a=myPage). Vaša prvá stránka je hotová!

## Vytvorenie stránky s novým kontrolérom

1. Ak chcete použiť vlastný nový kontrolér, musíte ho najskôr vytvoriť. Všetky kontroléry sa musia nachádzať v adresári  `App\Controllers\`. Nazvite ho
   napr. `MyFirstController`. Nezabudnite, že všetky kontroléry musia byť potomkom triedy `AControllerbase`.

2. V novom kontroléri vytvorte metódu `myPage()`. Celý kód triedy kontroléra môže vyzerať takto:

```php
class MyFirstController extends AControllerBase
{
    public function index(): Response
    {
        // TODO: Implement index() method.
    }

    public function myPage(): Response
    {
        return $this->html();
    }
}
```

3. Vytvorte pohľad `myPage.view.php` v adresári `App\Views\MyFirst\`. Obsah súboru môže byť rovnaký ako v predchádzajúcom príklade.

4. Do okna prehliadača napíšte URL adresu [http://localhost/?c=MyFirst&a=myPage](http://localhost/?c=MyFirst&a=myPage) a uvidíte výsledok. 