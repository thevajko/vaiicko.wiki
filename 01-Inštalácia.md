# Inštalácia

## Systémové požiadavky

- Ľubovoľný operačný systém, kde je možné spustiť _Docker_.

Alternatívne je možné vytvoriť vlastné behové prostredie s týmito SW komponentami:

- Webový server s nainštalovanou podporou PHP
- PHP min. vo verzii 8.0 a vyššej (s rozšírením PDO), odporúčame verziu 8.3, ktorá sa používa aj v _Docker_ konfigurácii
- MariaDB v10 (MySQL v5.7) a vyššia

## Stiahnutie frameworku

Framework sa nachádza v repozitári [https://github.com/thevajko/vaiicko](https://github.com/thevajko/vaiicko) na serveri [github.com](https://github.com).
Odporúčame buď z projektu spraviť `fork` a ten si naklonovať (`git clone`), alebo si projekt stiahnuť ako `.zip` a rozbaliť ho do adresára, ktorý najskôr
prepojíte so svojím git repozitárom. Ak máte nainštalovaný _Docker_, môže byť umiestnenie adresára ľubovoľné. Ak používate vlastný web server, napr. XAMPP
a pod., rozbaľte súbory do __WWW ROOT__ adresára (alebo podadresára).

> __Pozor!__ Verejne dostupný má byť len adresár `public`, v ktorom sa nachádza vstupný skript `index.php`. Ak používate vlastný web server, nastavte
> __document root__ na adresár `<root>/public`. Ak ste framework rozbalili do podadresára, aplikácia bude dostupná na adrese
> `http://localhost/<podadresár>/public/`.

## Docker

Framework obsahuje konfiguráciu pre spustenie v prostredí _Docker_. Predtým však musíte mať _Docker_  nainštalovaný a spustený. Inštalácia a konfigurácia napr.
_Docker desktop_ pre MS Windows je mimo rozsahu tohto manuálu.

Konfigurácia pre _Docker_ sa nachádza v adresári `<root>/docker`. Obsahuje základnú konfiguráciu pre spustenie a ladenie aplikácií. Všetky potrebné služby sú
definované v súbore `docker-compose.yml`.

Niekoľko doplňujúcich informácií ku konfigurácii:

- __www document root__ je nastavený na adresár `public` v adresári projektu. Aplikácia je dostupná na adrese [http://localhost/](http://localhost/)
- __web server__ je vytvorený z obrazu [ghcr.io/thevajko/vaii-web-server:main](https://github.com/thevajko/vaii-web-server) a obsahuje Apache s __PHP 8.4__
  a rozšírením __Xdebug 3__ na ladenie PHP kódu (port __9003__, režim "auto-start")
- __databázový server__ je MariaDB server, pri spustení kontajnera sa vytvorí databáza, jej meno a prihlasovacie údaje k nej sú uvedené v súbore `docker/.env`. 
  Databázu je možné pri spustení inicializovať a naplniť dátami pomocou vlastného sql skriptu (skriptov). Skripty musia byť umiestnené v adresári `docker/sql`. Skripty sa spustia len raz, pri vytvorení kontajnera. Pri reštarte sa skripty už opätovne nespúšťajú.
  Databázový server je lokálne dostupný na porte __3306__.
- __adminer__ (webová aplikácia na správu DB) beží na porte __8080__ a je dostupná cez prehliadač na adrese [http://localhost:8080/](http://localhost:8080/)

Podrobnejšie informácie o práci s _Docker_ konfiguráciou a databázou nájdete v článku [Práca s Dockerom a databázou](02-Práca-s-Dockerom-a-databázou).
