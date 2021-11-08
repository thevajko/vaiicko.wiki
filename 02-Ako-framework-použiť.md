Predpokladáme, že framework je nainštalovaný a spustelný. To znamená, že sa po zadaní `URL` zobrazuje zakladne zobrazenie frameworku.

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

