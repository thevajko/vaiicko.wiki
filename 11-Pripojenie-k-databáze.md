# Pripojenie k databázovému serveru

Framework v súčasnosti podporuje spoluprácu s databázovým serverom MariaDB (MySQL). Pokiaľ by ste chceli komunikovať s iným DB serverom, bolo by potrebné
vykonať zmeny v triedach `App\Core\DB\Connecton` a `App\Core\Model` (prípadne si vytvoriť vlastné). Na pripojenie k DB serveru sú potrebné
prihlasovacie údaje, ktoré je možné nájsť v triede `Config\Configuration`:

```php
    /**
     * DB settings
     */
    public const DB_HOST = 'db';  // see docker/docker-compose.yml
    public const DB_NAME = 'vaiicko_db'; // see docker/.env
    public const DB_USER = 'vaiicko_user'; // see docker/.env
    public const DB_PASS = 'dtb456'; // see docker/.env
```

Ak používate _docker_, ktorý je súčasťou inštalácie frameworku, tieto hodnoty nie je potrebné meniť, pretože sa DB server sa spustí ako jedna zo
služieb. A ak sa pozriete do súboru `docker\.env`, nájdete presne rovnaké parametre pre pripojenie, ktoré sa nastavia pri štarte databázového servera.

Framework sa automaticky pripojí k databázovému serveru vtedy, keď začnete komunikovať s databázou. Databázový server samozrejme musí byť naštartovaný (napr.
máte spustenú _docker_ konfiguráciu z FW). Napr., ak sa pokúsite načítať nejaké dáta z databázy, framework skontroluje, či je pripojený k databázovému serveru.
Ak nie je, pokúsi sa pripojiť. Ak už je databázový server pripojený, použite sa vytvorené pripojenie.

> Poznámka: Docker konfigurácia umožňuje, aby pri štarte DB servera sa v databázovom serveri spustili SQL skripty, ktoré sú umiestnené v adresári `docker\sql`.
> Tieto súbory (jeden, alebo viac) napr. môžu obsahovať príkazy na vytvorenie všetkých DB tabuliek, prípadne naplnenie tabuliek dátami.   
