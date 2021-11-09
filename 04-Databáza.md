# Pripojenie a konfigurácia

Ako prvé upravíme nastavenie na pripojenie k databáze v konfiguračnej triede `Configuration`, ktorá sa nachádza v `<root>/App/Config/Configuration.php`.

Naša implementácia využíva pre komunikáciu s databázov PHP PDO. Pre získanie referencie na PDO stačí na ľubovolnom mieste v kóde zavolať `Connection::connect()`.

# Jednoduchý SQL dopyt s parametrami

Ak chceme odoslať dopyt na databázu, urobíme to nasledovne:

```php
$pr = Connection::connect()->prepare('SELECT * FROM cars WHERE year > ? AND name = ?');
$pr->execute([2000, "Lada"]);
$cars = $pr->fetchAll();
```
# Trieda Model 