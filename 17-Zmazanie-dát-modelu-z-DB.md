# Zmazanie dát modelu z DB 

Zmazanie modelu, resp. zodpovedajúceho záznamu z DB tabuľky je veľmi jednoduché. Opäť potrebujete získať inštanciu príslušného modelu a potom zavolať metódu 
`delete()`. Metóda použije SQL príkaz `DELETE`. Celý postup je znázornený na tomto príklade:

```php
$id = (int)$request->value('id');
$post = Post::getOne($id);
if (is_null($post)) {
    throw new HttpException(404); // Not found
}
$post->delete();
```

Podobne ako pri zmene modelu v DB (príkaz `UPDATE`), je potrebné pred zmazaním skontrolovať, či taký záznam v DB existuje. Ak by metóda `getOne()` vrátila
`null`, volanie `$post->delete()` by skončilo chybou.

> __Poznámka:__ Ak sa záznam v DB medzičasom zmazal (napr. iným používateľom), metóda `delete()` vyhodí výnimku.
