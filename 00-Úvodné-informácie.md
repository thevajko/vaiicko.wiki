# O tomto frameworku

Tento framework vznikol na podporu výučby predmetu _vývoj aplikácií pre intranet a internet (VAII)_ na [Fakulte riadenia a informatiky](https://www.fri.uniza.sk/) [Žilinskej univerzity v Žiline](https://www.uniza.sk/). Framework je navrhnutý tak, aby bol čo najmenší a najjednoduchší. 

# Inštálácia

Framework je potrebné stiahnuť a rozbaliť do __WWW ROOT__ adresára. Prípadne ho priamo naklonovať z repozitára.

Ak máte nainštalovaný _Docker_, môže byť umiestnenie ľubovoľné. 
# Docker

Pred použítím konfigurácie pre _Docker_ je potrebné mať _Docker_ nainštalovaný a spustený.

Framework ma v adresári `<root>/docker` základnú konfiguráciu pre spustenie a debug web aplikácie. Všetky potrebné služby sú v `docker-compose.yml`. Niekoľko informacií k poskytovaným službám:

- __WWW document root__ je nastavený na adresár riešenia.
- Aplikácia sa dá spustiť pomocou dockera, kde sú služby:
    - __web server__ je z imagu [ghcr.io/thevajko/vaii-web-server:main](https://github.com/thevajko/vaii-web-server)
    - __databáza__ je relačná MariaDB a prihlasovacie údaje k databáze sú uvedené v súbore `.env` v adresári `docker`. Skripty pre auto import pri prvom spustenú kontainera sa umiestňujú do adresára `docker/sql`.
    - __adminer__ aplikácia, ktorá je spolupracuje s databázovým serverom na porte __8080__ a je dostupná na adrese [http://localhost:8080/](http://localhost:8080/)

