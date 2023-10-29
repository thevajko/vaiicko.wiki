# Presmerovanie akcie

V určitých situáciách potrebujeme presmerovať používateľa na inú akciu. Typickým príkladom je spracovanie formulára, kedy po úspešnom uložení dát,
chceme používateľa presmerovať na akciu so zoznamom všetkých záznamov. Prípadne, ak sa používateľ pokúša dostať na akciu, ktorá je dostupná len po úspešnom
prihlásení, mali by sme ho presmerovať najskôr na stránku s prihlasovacím formulárom.

Akciu presmerujeme priamo v kontroléri tak, že zmeníme odpoveď, ktorú vracia akcia. Nepoužijeme metódu `html()`, ktorá vráti inštanciu triedy `ViewResponse`,
ale metódu `redirect()`, ktorý vracia iný typ odpovede, a to inštanciu triedy `RedirectResponse`. Metódu umiestnime do kontroléra `Home`:

```php
    public function hi(): Response
    {
        return $this->redirect($this->url('hello'));
    }
```

Takto implementovaná akcia presmeruje používateľa na akciu `hello` v kontroléri `Home` vždy, keď do prehliadača zadá URL
adresu: [http://localhost/?c=Home&a=hi](http://localhost/?c=Home&a=hi). Všimnite si použitie pomocnej metódy `url()`, ktorá má parameter `'hello'`. Ak parameter
neobsahuje bodku, použije sa aktuálny kontrolér. O tvorbe URL adries je možné sa viac dozvedieť v článku [Vytváranie URL adries](07-Vytváranie-URL-adries.md). 

Kompletný popis parametrov metódy `url()` je možné nájsť v __PHPdoc__ dokumentácii k triede `LinkGenerator`.     