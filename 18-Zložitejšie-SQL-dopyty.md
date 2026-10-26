# Zložitejšie SQL dopyty

Na vytvorenie jednoduchej aplikácie, ktorá vykonáva všetky základné operácie s modelom (čítanie, ukladanie, editovanie, zmazanie), postačujú základné metódy,
ktoré poskytuje trieda `Framework\Core\Model`. Niekedy môže nastať situácia, že potrebujete vytvoriť vlastný SQL dopyt. Framework pre takéto situácie ponúka 
statickú metódu `executeRawSQL()` triedy `Model`. Metóda vykoná SQL dopyt s parametrami a vráti pole riadkov, kde každý riadok je asociatívne pole:

```php
$result = Post::executeRawSQL("SELECT MAX(`id`) AS max_post_id FROM `posts` WHERE `text` LIKE ?", ['A%']);
// $result[0]['max_post_id'] obsahuje výsledok 
```

Ak potrebujete s databázou pracovať priamo, spojenie na DB server získate metódou `getInstance()` triedy `Framework\DB\Connection`. So získaným spojením
je potom možné zostaviť vlastný SQL príkaz a ten potom poslať do databázového servera metódami triedy `PDO` z PHP:

```php
use Framework\DB\Connection;
use PDO;

$con = Connection::getInstance();
$stmt = $con->prepare("SELECT MAX(`id`) AS max_post_id FROM `posts`");
$stmt->execute();
$result = $stmt->fetch(PDO::FETCH_ASSOC);
// $result['max_post_id'] obsahuje výsledok 
```

> __Poznámka:__ Za správne zostavenie SQL príkazu je zodpovedný vývojár. Takisto interpretácia výsledku, ktorý vráti databázový server je na vývojárovi.
> Hodnoty od používateľa nikdy nevkladajte priamo do textu SQL príkazu, ale vždy ich posielajte ako parametre.
