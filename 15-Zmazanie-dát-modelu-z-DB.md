# Zmazanie dát modelu z DB 

Zmazanie modelu, resp. zodpovedajúceho záznamu z DB tabuľky je veľmi jednoduché. Opäť potrebujete získať inštanciu príslušného modelu a potom zavolať metódu 
`delete()`. Metóda použije SQL príkaz `DELETE`. Celý postup je znázornený na tomto príklade:

```php
$id = (int)$this->request()->getValue('id');
$post = Post::getOne($id);
$post->delete();
```

Podobne ako pri zmene modelu v DB (príkaz`UPDATE`), môžete pred zmazaním skontrolovať, či taký záznam v DB existuje. 