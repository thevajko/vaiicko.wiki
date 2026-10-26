# Práca s Dockerom a databázou

V tejto kapitole nájdete praktické informácie o tom, ako pracovať s _Docker_ konfiguráciou frameworku, ako pripraviť databázu pre vašu aplikáciu a ako
riešiť najčastejšie problémy.

## Spustenie a zastavenie

Všetky príkazy spúšťajte v adresári `<root>/docker`, kde sa nachádza súbor `docker-compose.yml` (prípadne použite tlačidlá vo vašom vývojovom prostredí
alebo v aplikácii _Docker Desktop_).

| Príkaz | Čo urobí |
|---|---|
| `docker compose up -d` | Vytvorí (ak ešte neexistujú) a spustí všetky kontajnery na pozadí. |
| `docker compose stop` | Zastaví kontajnery. Dáta v databáze zostanú zachované. |
| `docker compose start` | Opäť spustí zastavené kontajnery. |
| `docker compose down` | Zastaví a __zmaže__ kontajnery. Pri ďalšom `up` sa vytvorí __nová prázdna databáza__. |
| `docker compose logs web` | Zobrazí výpis (log) web servera, užitočné pri hľadaní chýb. |

> __Pozor!__ Databáza nemá v konfigurácii pomenovaný zväzok (_volume_), preto sa po príkaze `docker compose down` (alebo po zmazaní kontajnera v _Docker
> Desktop_) všetky dáta v databáze stratia. Štruktúru databázy a testovacie dáta si preto vždy udržiavajte v SQL skriptoch (pozri nižšie). Ak chcete
> zachovať dáta, používajte príkazy `stop` a `start`.

## Inicializácia databázy SQL skriptami

Pri prvom spustení (vytvorení) databázového kontajnera sa automaticky vykonajú všetky skripty s príponou `.sql` z adresára `docker/sql`, a to
v abecednom poradí. Preto je vhodné ich pomenovať s číselnou predponou, napr. `01-schema.sql` (vytvorenie tabuliek) a `02-data.sql` (testovacie dáta).
Skripty sa vykonávajú v databáze uvedenej v súbore `docker/.env` (štandardne `vaiicko_db`).

Príklad skriptu `docker/sql/01-schema.sql`:

```sql
CREATE TABLE `users`
(
    `id`       INT AUTO_INCREMENT PRIMARY KEY,
    `login`    VARCHAR(100) NOT NULL UNIQUE,
    `password` VARCHAR(255) NOT NULL,
    `role`     VARCHAR(20)  NOT NULL DEFAULT 'user'
) DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE `posts`
(
    `id`   INT AUTO_INCREMENT PRIMARY KEY,
    `text` TEXT NOT NULL
) DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
```

Príklad skriptu `docker/sql/02-data.sql` (heslo používateľa `admin` je `admin`, v DB je uložený jeho _hash_):

```sql
INSERT INTO `users` (`login`, `password`, `role`)
VALUES ('admin', '$2y$10$GRA8D27bvZZw8b85CAwRee9NH5nj4CQA6PDFMc90pN9Wi4VAWq3yq', 'admin');

INSERT INTO `posts` (`text`)
VALUES ('Prvý príspevok'),
       ('Druhý príspevok');
```

> __Poznámka:__ Na uloženie textov s diakritikou používajte znakovú sadu `utf8mb4`.

### Ako skripty spustiť znova

Skripty sa spúšťajú __len pri vytvorení__ databázového kontajnera. Ak skript zmeníte, existujúca databáza sa nezmení. Máte dve možnosti:

* zmazať kontajnery príkazom `docker compose down` a znova ich vytvoriť príkazom `docker compose up -d` (databáza sa vytvorí znova a skripty sa vykonajú),
* zmenu vykonať ručne, napr. v aplikácii _Adminer_ (a nezabudnúť ju zapísať aj do skriptu).

> __Pozor!__ Ak skript obsahuje chybu, databázový kontajner sa nemusí spustiť. Príčinu nájdete vo výpise `docker compose logs db`.

## Adminer

Webová aplikácia _Adminer_ je dostupná na adrese [http://localhost:8080/](http://localhost:8080/). Prihlasovacie údaje:

| Položka | Hodnota |
|---|---|
| Systém | MySQL / MariaDB |
| Server | `db` |
| Používateľ | `vaiicko_user` |
| Heslo | `dtb456` |
| Databáza | `vaiicko_db` |

V _Admineri_ môžete vytvárať a meniť tabuľky, prezerať a upravovať dáta a spúšťať SQL príkazy. Cez voľbu __Export__ si môžete aktuálnu štruktúru
a dáta databázy uložiť do SQL súboru a ten potom umiestniť do adresára `docker/sql`.

## Najčastejšie problémy

* __Port 80 (alebo 3306, 8080) je obsadený__ – na počítači už beží iný web server (napr. XAMPP, IIS) alebo databázový server. Buď ho zastavte, alebo
  v súbore `docker-compose.yml` zmeňte port, napr. `"127.0.0.1:8000:80"`. Aplikácia potom bude dostupná na adrese `http://localhost:8000/`.
* __Zmeny v PHP súboroch sa neprejavujú__ – adresár projektu je do kontajnera pripojený priamo, zmeny sa prejavia okamžite. Skontrolujte, či máte
  súbor uložený a či upravujete súbor v správnom adresári.
* __Chyba „Connection failed“__ – databázový kontajner nebeží alebo sa ešte len inicializuje (pri prvom spustení to môže trvať niekoľko sekúnd).

## Vlastný web server (XAMPP a pod.)

Ak nepoužívate _Docker_, musíte databázu vytvoriť ručne (napr. v aplikácii phpMyAdmin), spustiť v nej vaše SQL skripty a v súbore `App/Configuration.php`
nastaviť prihlasovacie údaje k vášmu databázovému serveru, napr.:

```php
public const DB_HOST = 'localhost';
public const DB_NAME = 'vaiicko_db';
public const DB_USER = 'root';
public const DB_PASS = '';
```
