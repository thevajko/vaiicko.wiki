# Autorizácia

Pri niektorých aplikáciách je nutné riešiť autorizáciu komplikovanejším spôsobom. Len informácia, či je používateľ prihlásený, alebo nie, nestačí. Napr. ak
by mali jednotliví používatelia v aplikácii definované role, tak môžete chcieť, aby používateľ _admin_ mal dostupné iné akcie ako "bežný" používateľ.
Framework na tento účel používa metódu `authorize()`, ktorá bola uvedená aj v článku [Autentifikácia](19-Autentifikácia.md).

V tejto metóde je možné implementovať autorizačnú logiku pre všetky akcie príslušného kontroléra. V zadaní aplikácie môže byť napr. podmienka, že príspevok
(model `Post`), môže editovať a zmazať len používateľ, ktorý ho vytvoril, ale pridávať príspevok môžu všetci prihlásení používatelia. Implementáciu takejto
autorizácie nájdete na nasledujúcom príklade:

```php
    public function authorize($action): bool
    {
        switch ($action) {
            case 'add' :
              return $this->app->getAuth()->isLogged();
            case 'edit' :
            case 'delete' :
                $id = (int)$this->request()->getValue("id");
                $post = Post::getOne($id);
                return $this->app->getAuth()->isLogged() && ($post?->getAuthor() == $this->app->getAuth()->getLoggedUserName());
            default:
                return false;
        }
    }
```

> __Poznámka:__ Je dobrou praxou na koniec autorizácie pridať prípad `default`, ktorý zakáže všetky ostatné metódy (aj keď zatiaľ neexistujú). Ak budete 
> pridávať novú akciu, tak ju nebude možné spustiť, kým nepridáte spôsob jej autorizácie.  

> __Pozor!__ Ak by ste sa pokúsili získať meno prihláseného používateľa v situácii, keď nie je používateľ prihlásený, framework vyhodí výnimku a 
> nepresmeruje používateľa na prihlasovaciu stránku, pretože takto vytvorený kód je chybný. 
