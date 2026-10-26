# Autorizácia

Pri niektorých aplikáciách je nutné riešiť autorizáciu komplikovanejším spôsobom. Len informácia, či je používateľ prihlásený, alebo nie, nestačí. Napr. ak
by mali jednotliví používatelia v aplikácii definované role, tak môžete chcieť, aby používateľ _admin_ mal dostupné iné akcie ako "bežný" používateľ.
Framework na tento účel používa metódu `authorize()`, ktorá bola uvedená aj v článku [Autentifikácia](25-Autentifikácia).

Metóda `authorize()` sa volá __pred každou akciou__ kontroléra. Ak vráti `false`, akcia sa nevykoná a neprihlásený používateľ je presmerovaný na
prihlasovaciu stránku, prihlásený dostane chybu _403 - Forbidden_.

## Autorizácia podľa vlastníka záznamu

V tejto metóde je možné implementovať autorizačnú logiku pre všetky akcie príslušného kontroléra. V zadaní aplikácie môže byť napr. podmienka, že príspevok
(model `Post`, ktorý má atribút `author` s loginom autora), môže editovať a zmazať len používateľ, ktorý ho vytvoril, ale pridávať príspevok môžu všetci
prihlásení používatelia a zoznam príspevkov môže vidieť ktokoľvek. Implementáciu takejto autorizácie pre akcie z článku
[Spracovanie formulárov](20-Spracovanie-formulárov) nájdete na nasledujúcom príklade:

```php
public function authorize(Request $request, string $action): bool
{
    switch ($action) {
        case 'index':
            return true;
        case 'add':
            return $this->user->isLoggedIn();
        case 'edit':
        case 'save':
        case 'delete':
            if (!$this->user->isLoggedIn()) {
                return false;
            }
            $id = (int)$request->value('id');
            if ($id === 0) {
                return $action === 'save'; // ukladanie nového príspevku
            }
            $post = Post::getOne($id);
            // neexistujúci príspevok povolíme, akcia sama vráti chybu 404
            return $post === null || $post->getAuthor() === $this->user->getName();
        default:
            return false;
    }
}
```

> __Poznámka:__ Je dobrou praxou na koniec autorizácie pridať prípad `default`, ktorý zakáže všetky ostatné metódy (aj keď zatiaľ neexistujú). Ak budete 
> pridávať novú akciu, tak ju nebude možné spustiť, kým nepridáte spôsob jej autorizácie.  

> __Poznámka:__ V tomto príklade sa príspevok načíta z DB dvakrát, raz v metóde `authorize()` a raz v akcii. Pri jednoduchých aplikáciách to nevadí.
> Ak tomu chcete predísť, môžete načítaný model uložiť do privátneho atribútu kontroléra a v akcii ho znova použiť.

> __Pozor!__ Ak používateľ nie je prihlásený, metóda `$this->user->getName()` vráti `null`. Ak by ste však volali inú metódu identity
> (napr. `$this->user->getRole()`), framework vyhodí výnimku a nepresmeruje používateľa na prihlasovaciu stránku, pretože takto vytvorený kód je chybný.
> Preto vždy najskôr overte, či je používateľ prihlásený.

## Roly používateľov

Ak majú používatelia priradené roly (napr. stĺpec `role` v tabuľke `users`, pozri model `User` v článku [Autentifikácia](25-Autentifikácia)), rolu
prihláseného používateľa získate volaním `$this->user->getRole()`. Volanie sa prepošle objektu identity, ktorý bol uložený pri prihlásení. Napríklad
kontrolér, v ktorom môžu zoznam a detail vidieť všetci prihlásení používatelia, ale ostatné akcie len administrátor:

```php
public function authorize(Request $request, string $action): bool
{
    if (!$this->user->isLoggedIn()) {
        return false;
    }
    return match ($action) {
        'index', 'detail' => true,
        'add', 'edit', 'save', 'delete' => $this->user->getRole() === 'admin',
        default => false,
    };
}
```

## Autorizácia v pohľadoch

Používateľovi je vhodné nezobrazovať odkazy a tlačidlá na akcie, ktoré nemôže vykonať. V pohľade na to použite premennú `$user`:

```php
<?php if ($user->isLoggedIn() && $user->getRole() === 'admin') : ?>
    <a href="<?= $link->url('post.add') ?>" class="btn btn-success">Nový príspevok</a>
<?php endif ?>

<?php if ($user->isLoggedIn() && $post->getAuthor() === $user->getName()) : ?>
    <a href="<?= $link->url('post.edit', ['id' => $post->getId()]) ?>">Upraviť</a>
<?php endif ?>
```

> __Pozor!__ Skrytie odkazu v pohľade __nie je__ zabezpečenie. Používateľ môže URL adresu akcie zadať do prehliadača priamo. Každú akciu preto musí
> chrániť metóda `authorize()` v kontroléri, skrývanie v pohľade slúži len na pohodlie používateľa.
