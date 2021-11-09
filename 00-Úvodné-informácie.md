# O tomto frameworku

Tento framework vznikol na podporu výučby predmetu _Vývoj aplikácií pre intranet a internet (VAII)_ na [Fakulte informatiky a riadenia](https://www.fri.uniza.sk/) [Žilinskej univerzity v Žiline](https://www.uniza.sk/). Framework je navrhnutý tak, aby bol čo najmenší a najjednoduchší. 

# Inštálácia

Framework je potrebné stiahnuť a rozbaliť do __WWW ROOT__ adresára. Prípadne ho priamo naklonovať z repozitára.

Ak máte nainštalovaný _Docker_, môže byť umiestnenie ľubovolné. Projekt má v adresári `<root>/docker` základnú konfiguráciu pre spustenie potrebných služieb.

# Docker

Pred použítím konfigurácie pre _Docker_ je potrebné mať _Docker_ nainštalovaný a spustený.

Framework ma v adresári `<root>/docker` základnú konfiguráciu pre spustenie a debug web aplikácie. Všetky potrebné služby sú v `docker-compose.yml`. Pár informacií k zostaveným službám:

 - __WWW document root__ je nastavený na adresár riešenia. Web bude dostupný na adrese [http://localhost/](http://localhost/). Server má pridaný modul pre ladenie móde" (`xdebug.start_with_request=yes`).
 - webový server beží na __PHP 8.0__ s [__Xdebug 3__](https://xdebug.org/) nastavený na port __9000__ v "auto-štart" móde
 - PHP ma doinštalované rozšírenie __PDO__
 - databázový server s vytvorenou _databázou_ na porte __3306__ a bude dostupný na `localhost:3306`. Prihlasovacie údaje k databáze sú:
   - MYSQL_ROOT_PASSWORD: db_user_pass
   - MYSQL_DATABASE: databaza
   - MYSQL_USER: db_user
   - MYSQL_PASSWORD: db_user_pass
 - phpmyadmin server, ktorý je automatický napojený na databázový server na porte __8080__ a bude dostupný na adrese [http://localhost:8080/](http://localhost:8080/)

