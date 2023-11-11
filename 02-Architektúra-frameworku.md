# Architektúra frameworku

Celý koncept fungovania frameworku _Vaiičko_ je postavený na architektonickom vzore __MVCv2__ - __Model-View-Controller__. Úlohou frameworku je naučiť sa, ako
MVC architektúra funguje, odľahčiť vývojára od rutinných častí vývoja a sústrediť jeho pozornosť na tvorbu aplikačnej logiky pre vytváranú webovú aplikáciu.

## Použitie architektonického návrhového vzoru MVC

MVC framework, ako už z jeho názvu vyplýva, sa skladá z troch komponentov:

* __Model__ - Tvoria ho triedy, ktoré reprezentujú dátový stav aplikácie. Dáta nemusia byť nutne perzistentne ukladané. Podľa potreby ich je však možné
  ukladať cez napr. dátovú vrstvu do ľubovoľného úložiska, v prípade nášho frameworku do SQL databázy MariaDB. Táto časť je zodpovedná za prácu s dátami,
  ich načítavanie a ukladanie. Nemala by sa v nej vykonávať žiadna aplikačná logika ani generovať odpoveď na žiadosť používateľa.
* __View__ - Je časť architektúry, ktorej úlohou je zobrazenie používateľského rozhrania (pohľadu) pre používateľa. V prípade nášho frameworku je výstup
  tvorený `HTML` kódom v kombinácii s `PHP`. Framework nepoužíva žiadny šablónovací systém, ale na tvorbu šablón je použitý jazyk `PHP`. Ani v tejto
  časti by sa nemala vyskytovať žiadna aplikačná logika, jediná akceptovateľná výnimka je logika pre formátovanie HTML odpovede.
* __Controller__ - Obsahuje triedy, ktoré majú na starosti aplikačnú logiku a reagujú na používateľské vstupy. V prípade webových aplikácií ide o
  reakciu na `HTTP` žiadosť. Po spracovaní žiadosti a vykonaní príslušnej časti aplikačnej logiky, vytvorí dáta (ak je to potrebné) pre pohľad, tento pohľad
  vytvorí a pošle používateľovi ako odpoveď na jeho žiadosť. Vrstva takisto komunikuje s modelom, od ktorého získava dáta a žiada ho o ich uloženie. Kontrolér
  zvyčajne obsahuje aplikačnú logiku spoločnú práve pre jednu entitu.

Proces spracovania požiadavky od používateľa sa riadi procesmi definovanými v architektúre MVC a postupne sa s nimi zoznámite.  