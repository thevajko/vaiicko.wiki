## Koncept fungovania

Celý koncept fungovania frameworku _Vaiičko_ je postavený na architektonickom vzore __MVCv2__ - __Model- View-Controller__. Úlohou frameworku je odľahčiť programátora od nutných a rutinných častí programovania a sústrediť jeho pozornosť na časti špecifické pre danú webovú aplikáciu.

Vývojár sa sústreďuje na:
* __Model__ - Sú triedy, ktoré reprezentujú dátový stav aplikácie. Tie je možné ukladať cez napr. dátovú službu do ľubovolného perzistentného úložiska
* __View__ - Je časť logiky, ktorá čisto zobrazuje UI pre používateľa. V prípade web frameworku je výstup tvorený `HTML` kódom.
* __Controller__ - Je vrstva, v ktorej sa vykonáva samotná logika aplikácie a reakcia na používateľské vstupy. V prípade webových aplikácií ide o reakciu na `HTTP` žiadosť.

## Konvencia rozdelenia logiky a služby

>!!! Pre zjednodušenie vývoja doporučujeme sa držať konvencií frameworku. Ako prvé je potrebné si ujasniť, akú logiku ideme implementovať a následne ju rozdeliť na jednotlivé časti, ktoré zaradíme podla ich použitia.

Ak stále neviete, ako správne zaradiť jednotlivé časti aplikácie, možno Vám pomôže nasledovný text.

### Model

_Model_ predstavuje výlučne dátovú časť aplikácie t.j. jej aktuálny stav. Jedná sa teda výlučne o dáta a nesmie obsahovať žiadnu čast logiky aplikácie alebo zobrazenia. Tieto dáta pritom nemusia byť perzistentne uchovávané.  

Pokiaľ máme v aplikácií používateľov, vytvoríme triedu, ktorá bude predstavovať jednotlivého používateľa. Vytvoríme napr. triedu `User`, ktorej pridáme napr. dva atribúty, a to __používateľské meno__ a __hash hesla pre prihlásenie__.

Dôležité je, aby táto trieda obsahovala len logiku týkajúcu sa __dát__ používateľa a ničoho iného. To zahŕňa vytvorenie `get` a `set` _metód_ pre prístup k _privátnym atribútom_ a _pridanie metód pre prístup k privátnym atribútom a pridanie metód pre získanie dodatočných relačných dát. 

__Napríklad:__ Ak používateľ môže pridávať príspevky, tak ich chceme vedieť všetky načítať. Pridáme teda na úrovni _modelu_ (do triedy `User`) metódu `getAllUserComments()`, ktorej návratová hodnota bude tvorená kolekciou komentárov vytvorených daným používateľom. __V žiadnom prípadne nemôže _model_ obsahovať logiku prihlásenia, odhlásenia alebo overenia hesla.__

### View

`View` dostane dáta, ktoré v nejakej forme zobrazí. V našom frameworku mu dáta predáva _controller_ (o tom podrobnejšie neskôr). _View_ by sa preto nemal nijako referenciami odkazovať na ďalšie časti aplikácie. Akceptovateľnú výnimku tvorí spoločná logika pre formátovanie výstupu, prípadne volanie služieb.

### Controller

Pokiaľ je zadaná nejaká `URL` adresa, framework ju interpretuje a zavolá jej zodpovedajúcu metódu zodpovedajúceho _controllera_. To znamená, že za voľbu zobrazenia danej stránky je zodpovedná __metóda__ _controllera_.

Tento spôsob umožňuje zhlukovať riadenie jednotlivých stránok webovej aplikácie. Preto môžeme vytvoriť samostatný _controller_ pre logické celky, ako napr.: prihlasovanie a odhlasovanie používateľa, administračné rozhranie správy používateľov a stránky prístupné bez prihlásenia.

Logika obsiahnutá v metódach _contorollera_ je miesto, kde sa logika skladá ako lego dohromady.

### Služby

Existuje jedna kategória logiky, ktorá sa nedá vždy dobre zaradiť do časti MVC. Jedná sa o časti samostatnej logiky, ktorá sa da použiť na viacerých miestach. Jedná sa o __služby__.

Príkladom _služby_ je trieda, ktorá komunikuje z databázou (upravuje, maže, vkladá alebo získava dáta). Tato služba nie je ani _model_, ale ani _controller_ (aj keď ju podvedome chceme zaradovať k modelovej vrstve). Ďalším príkladom môže byť trieda, ktorá odosiela e-maily, generuje PDF, získava dáta z Google maps alebo nejakého API rozhrania, overuje používateľa, či nie je robot (Captcha), vytvára logy, a pod.