# Zložitejšie SQL dopyty

Na vytvorenie jednoduchej aplikácie, ktorá vykonáva všetky základné operácie s modelom (čítanie, ukladanie, editovanie, zmazanie), postačujú základné metódy,
ktoré poskytuje trieda `App\Core\Model`. Niekedy môže nastať situácia, že vývojár potrebuje vytvoriť vlastný SQL dopyt. Framework pre takéto situácie
ponúka metódu `getConnection()` z triedy `App\Core\Model`. So získaným spojením na DB server je potom možné zostaviť vlastný SQL príkaz a ten potom poslať
do databázového servera metódami triedy `PDO` z PHP:

```php
$con = Model::getConnection();
$stmt = $con->prepare("SELECT MAX(id) AS MAX_POST_ID FROM posts");
$stmt->execute();
$result = $stmt->fetch(PDO::FETCH_ASSOC);
// $result['MAX_POST_ID'] obsahuje výsledok 
```

> Poznámka: Za správne zostavenie SQL príkazu je zodpovedný vývojár. Takisto interpretáciu výsledku, ktorý vráti databázový server je na vývojárovi. V tomto 
> prípade, aj keď výsledkom SQL dopytu by bolo pole inštancií modelov, za správne vytvorenie tried modelov a ich naplnenie dátami je zodpovedný vývojár.  
