# Pripojenie a konfigurácia

Ako prvé upravíme nastavenie na pripojenie k databáze v konfiguračnej triede `Configuration`, ktorá sa nachádza v `<root>/App/Config/Configuration.php`.

Naša implementácia využíva pre komunikáciu s databázov PHP PDO. Pre získanie referencie na PDO stačí na ľubovolnom mieste v kóde zavolať `Connection::connect()`.

## Jednoduchý SQL dopyt s parametrami

Ak chceme odoslať dopyt na databázu, urobíme to nasledovne:

```php
$pr = Connection::connect()->prepare('SELECT * FROM cars WHERE year > ? AND name = ?');
$pr->execute([2000, "Lada"]);
$cars = $pr->fetchAll();
```
# Trieda Model 

Pre uľahčenie programovania pri komunikácií s databázovu sme pripravili podpornú triedu `Model` nachádzajúcu sa v `<root>/App/Code/Model.php`.

Táto trieda obsahuje generické altoritmy pre:
1. riešenie základných CRUD operáci
2. najdenie záznamu podla ID
3. získanie zoznamu všekých záznamov
4. konverziu do JSON

Aby ale logika fungovala, musí mať aktuálna trieda ako predka triedu `Model`. Tá je abstraktná a núti potomka implementovať dve metódy:

1. `setDbColumns()` - jej návratovou hodnotu je pole obsahujúce názvy stĺpcov z DB. POZOR! Mapuju sa iba atributy, ktoré sú tu zadané.
2. `setTableName()` - jej návratovou hodnotou je názov zodpovedajúcej tabulky z DB

Pokial máme v databáze tabuľku `Users`, ktorá má stĺpce `id`,`login` a `hash` vytvoríme model nasledovne:

```php
class User extends \App\Core\Model
{
    public $id;
    public $login;
    public $hash;

    static public function setDbColumns()
    {
        return [ 'id' ,'login', 'hash' ];
    }

    static public function setTableName()
    {
        return "users";
    }
}
```
!!! POZOR !!! nazvy atribútov objektu musia byt verejne a mať rovnaký názov ako sú stĺpce v databáze.

Následne môžeme začať používať výber používateľov nasledovne:
 
```php
$allUsers = \User::getAll();
$filteredUsers = \User::getAll("id > ?", [ 10 ]);

// zmazanie
\User::getOne(4)->delete()

// zmena hesla
$u = \User::getOne(34);
$u->hash = Auth::generatePassHash("noveheslo");
$u->save();

// vytvorenie noveho pouzivatela
$u = new \User();
$u->login = "novy@user.sk";
$u->hash = Auth::generatePassHash("noveheslo");
$u->save();

```

Framework pokrýva iba tieto elementárne operácie. Pokročilejšie funkcie je potrebné implementovat samostatne.

# PDO Debug režim

V prípade ak potrebuje získať zoznam dopytov, ktoré boli zaslané na DB a aplikácia používa výlučne triedu `Connection` a `Model` je možné ich zobraziť na konci stránky. Stačí ak hodnototu `Configuration::DEBUG_QUERY` nastav=ime na hodnotu `true`.

