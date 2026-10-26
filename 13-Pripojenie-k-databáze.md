# Pripojenie k databázovému serveru

Framework v súčasnosti podporuje spoluprácu s databázovým serverom MariaDB (MySQL). Pokiaľ by ste chceli komunikovať s iným DB serverom, bolo by potrebné
vykonať zmeny v triedach `Framework\DB\Connection` a `Framework\Core\Model` (prípadne si vytvoriť vlastné). Na pripojenie k DB serveru sú potrebné
prihlasovacie údaje, ktoré je možné nájsť v triede `App\Configuration` (súbor `App/Configuration.php`):

```php
    /**
     * Database connection settings.
     */
    public const DB_HOST = 'db';  // Hostname for the database service (defined in docker/docker-compose.yml)
    public const DB_NAME = 'vaiicko_db'; // Database name (defined in docker/.env)
    public const DB_USER = 'vaiicko_user'; // Username for database access (defined in docker/.env)
    public const DB_PASS = 'dtb456'; // Password for database access (defined in docker/.env)
```

Ak používate _docker_, ktorý je súčasťou inštalácie frameworku, tieto hodnoty nie je potrebné meniť, pretože DB server sa spustí ako jedna zo
služieb. A ak sa pozriete do súboru `docker/.env`, nájdete presne rovnaké parametre pre pripojenie, ktoré sa nastavia pri štarte databázového servera.

Framework sa automaticky pripojí k databázovému serveru vtedy, keď začnete komunikovať s databázou. Databázový server samozrejme musí byť naštartovaný (napr.
máte spustenú _docker_ konfiguráciu z FW). Napr., ak sa pokúsite načítať nejaké dáta z databázy, framework skontroluje, či je pripojený k databázovému serveru.
Ak nie je, pokúsi sa pripojiť. Ak už je databázový server pripojený, použije sa vytvorené pripojenie.

> __Poznámka:__ Docker konfigurácia umožňuje, aby sa pri prvom štarte DB servera spustili SQL skripty, ktoré sú umiestnené v adresári `docker/sql`. Tieto
> súbory (jeden, alebo viac) môžu obsahovať napr. príkazy na vytvorenie všetkých DB tabuliek a naplnenie tabuliek dátami.

Ako pripraviť SQL skripty, pracovať s aplikáciou _Adminer_ a nastaviť pripojenie pri vlastnom web serveri, nájdete v článku
[Práca s Dockerom a databázou](02-Práca-s-Dockerom-a-databázou).
