# Autorizácia

Pri niektorých aplikáciách je nutné riešiť autorizáciu komplikovanejším spôsobom. Len informácia, či je používateľ prihlásený, alebo nie, nestačí. Napr. ak
by mali jednotliví používatelia v aplikácii definované role, tak môžete chcieť, aby používateľ _admin_ mal dostupné iné akcie ako "bežný" používateľ.
Framework na tento účel používa metódu `authorize()`, ktorá bola uvedená aj v článku [Autentifikácia](19-Autentifikácia).

V tejto metóde je možné implementovať autorizačnú logiku pre všetky akcie príslušného kontroléra. V zadaní aplikácie môže byť napr. podmienka, že príspevok
(model `Post`), môže editovať a zmazať len používateľ, ktorý ho vytvoril, ale pridávať príspevok môžu všetci prihlásení používatelia. Implementáciu takejto
autorizácie nájdete na nasledujúcom príklade:

```php
public function authorize(Request $request, string $action): bool
{
    switch ($action) {
        case 'add' :
            return $this->user->isLoggedIn();
        case 'edit' :
        case 'delete' :
            if (!$this->user->isLoggedIn()) {
                return false;
            }
            $post = Post::getOne((int)$request->value("id"));
            return $post?->getAuthor() == $this->user->getName();
        default:
            return false;
    }
}
```

> __Poznámka:__ Je dobrou praxou na koniec autorizácie pridať prípad `default`, ktorý zakáže všetky ostatné metódy (aj keď zatiaľ neexistujú). Ak budete 
> pridávať novú akciu, tak ju nebude možné spustiť, kým nepridáte spôsob jej autorizácie.  

> __Pozor!__ Ak používateľ nie je prihlásený, metóda `$this->user->getName()` vráti `null`. Ak by ste však volali inú metódu identity
> (napr. `$this->user->getRole()`), framework vyhodí výnimku a nepresmeruje používateľa na prihlasovaciu stránku, pretože takto vytvorený kód je chybný.
> Preto vždy najskôr overte, či je používateľ prihlásený.
