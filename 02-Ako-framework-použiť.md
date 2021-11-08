Predpokladáme, že framework je nainštalovaný a spustelný. To znamená, že sa po zadaní `URL` zobrazuje zakladne zobrazenie frameworku.


## URL a Controll
Ak máme Vaiijicko spustene cez Docker a zadáme `URL` napr. `http://localhost/?c=Home&a=contact`, vidíme v `URL` dva `GET` parametre:

1. Parameter __c__ - Obsahuje __prefix__ kontrolera, ktorý sa má použiť pre zavolanie nejakej akcie. Ak tento paramerer nie je prítomný jeho hodnota sa nastaví na hodnotu `Home`.
1. Parameter __a__ - Definuje, ktorá metóda z kontrolera sa vykona.  Ak tento paramerer nie je prítomný jeho hodnota sa nastaví na hodnotu `index`.


## Pridanie vlastnej stranky

Ako prvé je potrebné vytvoriť nový kontroler. Ten vytvoríme v adresáry `<root>/App/Controllers` a nazveme ho `TestController`. Nesmieme zabudnuť zadefinovať ako predka triedu `AControllerBase`. Náš novo vytvorený kontroler bude vyzerať nasledovne:

```PHP
<?php

namespace App\Controllers;

use App\Core\AControllerBase;
use App\Core\Responses\Response;

class TestController  extends AControllerBase
{

    public function index()
    {
        // TODO: Implement index() method.
    }
}
```


