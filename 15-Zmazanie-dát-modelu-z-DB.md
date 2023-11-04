# Zmazanie dát modelu z DB 

Zmazanie modelu, resp. zodpovedajúceho záznamu z DB tabuľky je veľmi jednoduché. Opäť potrebujeme získať inštanciu príslušného modelu a potom zavolať metódu 
`delete()`. Metóda použije SQL príkaz `DELETE`. Celý postup je znázornený na tomto príklade:

```php
$id = (int)$this->request()->getValue('id');
$post->delete();
```

Podobne ako pri operácii zmeny modelu v DB (príkaz`UPDATE`), môžeme pred zmazaním skontrolovať, či taký záznam v DB existuje. 