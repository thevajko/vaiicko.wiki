# Tvorba vlastného modelu

Ak chcete, aby vaša aplikácia spolupracovala s databázou, je potrebné si vytvoriť __model__. Model predstavuje entitu, ktorá má zvyčajne
reprezentáciu v databáze vo forme __tabuľky__. Jedna aplikácia zvyčajne obsahuje viacero modelov a aj v databáze sa bude nachádzať viacero DB tabuliek.

## Ako si vytvoriť vlastný model

Súbor s triedou modelu je potrebné umiestniť do adresára `App/Models` (menný priestor `App\Models`). Ak chcete, aby model mal schopnosť čítať a zapisovať
z/do databázy, je potrebné, aby mal ako predka triedu `Framework\Core\Model`. Trieda modelu musí spĺňať tieto požiadavky:

* Model musí mať konštruktor bez parametrov (alebo žiadny),
* atribúty modelov musia byť označené `protected` (alebo `public`), atribúty označené `private` framework nedokáže uložiť do DB,
* pre __každý__ stĺpec DB tabuľky musí model obsahovať atribút s rovnakým názvom. Ak v tabuľke existuje stĺpec, ku ktorému v modeli nie je atribút,
  framework pri načítaní dát vyhodí výnimku so zoznamom chýbajúcich atribútov.

Ďalšie konvencie nie sú povinné, ale značne vám zjednodušia prácu s modelom:

* Atribút modelu predstavujúci primárny kľúč je vhodné pomenovať `id`, v DB tabuľke by mal byť primárny kľúč označený atribútom `AUTO_INCREMENT`,
* názov triedy by mal byť v angličtine a v jednotnom čísle,
* názov tabuľky v DB by mal byť v angličtine, v množnom čísle a malými písmenami (napr. model `Post` a tabuľka `posts`), potom je framework schopný
  automaticky prepojiť model a DB tabuľku.

O preklad názvu modelu na názov tabuľky sa stará pomocná trieda `Framework\Support\Inflect`. Názov triedy prevedie na malé písmená a pomocou
pravidiel anglickej gramatiky vytvorí jeho množné číslo. Preto je dôležité, aby názvy modelov boli v angličtine. Trieda pozná nielen pravidelné
tvary, ale aj niektoré výnimky:

| Model | Tabuľka |
|---|---|
| `Post`, `User`, `Comment` | `posts`, `users`, `comments` |
| `Category`, `Reply` | `categories`, `replies` |
| `Address`, `Status` | `addresses`, `statuses` |
| `Person`, `Child` | `people`, `children` |
| `News` | `news` |
| `BlogPost` | `blogposts` (veľké písmená v strede názvu sa nezachovajú, podčiarnik sa nepridá) |

> __Pozor!__ Pravidlá triedy `Inflect` nepokrývajú všetky slová a niekedy vytvoria nesprávny tvar (napr. z modelu `Human` vznikne tabuľka `humen`).
> Ak si nie ste istí, aký názov tabuľky framework odvodí, alebo sa vám odvodený názov nepáči, nastavte ho v modeli priamo pomocou statického atribútu
> `$tableName` (pozri časť [Odlišné názvy tabuliek a stĺpcov](#odlišné-názvy-tabuliek-a-stĺpcov)). Na základe názvu triedy sa názov tabuľky odvodí
> len vtedy, ak `$tableName` nie je nastavený.

> __Poznámka:__ Model nemusí nutne spolupracovať s databázou. Potom ani nemusí mať predka `Framework\Core\Model`.

Model by mal obsahovať všetky atribúty a ich _get_ a _set_ metódy. Okrem toho môže obsahovať ďalšie metódy, ktorých úlohou je pripraviť dáta pre
aplikačnú logiku kontroléra. Nemal by však obsahovať žiadnu aplikačnú logiku! Jednoduchú triedu je možné nájsť v nasledovnom príklade:

```php
<?php

namespace App\Models;

use Framework\Core\Model;

class Post extends Model
{
    protected ?int $id = null;
    protected ?string $text = null;

    public function getId(): ?int
    {
        return $this->id;
    }

    public function getText(): ?string
    {
        return $this->text;
    }

    public function setText(string $text): void
    {
        $this->text = $text;
    }
}
```

> __Poznámka:__ `setId()` metódu zvyčajne nevytvárate, pretože o vkladanie správnej hodnoty do tohto atribútu sa stará DB server pri vkladaní modelu do DB, 
> (ak má primárny kľúč v DB tabuľke nastavený atribút `AUTO_INCREMENT`).

> __Pozor!__ Typované atribúty inicializujte (napr. `= null`). Ak by ste napr. pri novom modeli čítali neinicializovaný atribút, PHP vyhodí chybu.

## Odlišné názvy tabuliek a stĺpcov

Ak sa názov tabuľky, primárneho kľúča alebo stĺpcov líši od konvencií, môžete ich v modeli nastaviť pomocou statických atribútov:

```php
class Post extends Model
{
    protected static ?string $tableName = 'blog_posts';      // názov DB tabuľky
    protected static ?string $primaryKey = 'post_id';        // názov stĺpca s primárnym kľúčom
    protected static array $columnsMap = [                   // mapovanie: stĺpec v DB => atribút modelu
        'post_id' => 'id',
        'created_at' => 'createdAt',
    ];

    protected ?int $id = null;
    protected ?string $text = null;
    protected ?string $createdAt = null;
}
```

Ak v DB používate názvy stĺpcov v tvare `snake_case` (napr. `created_at`) a v modeloch `camelCase` (napr. `createdAt`), nemusíte mapovanie uvádzať pre
každý stĺpec. Stačí v súbore `App/Configuration.php` nastaviť konštantu `DB_CONVENTIONS_CLASS` na `Framework\DB\SnakeConventions::class`.

## Dátové typy

Pri načítaní z databázy framework vloží hodnoty stĺpcov do atribútov modelu. Typy atribútov zvoľte podľa typu stĺpca:

| Typ stĺpca v DB | Typ atribútu v PHP | Poznámka |
|---|---|---|
| `INT`, `BIGINT` | `?int` | |
| `FLOAT`, `DOUBLE` | `?float` | |
| `DECIMAL` | `?string` | Hodnota príde ako reťazec, napr. `"12.50"`, aby sa nestratila presnosť. |
| `VARCHAR`, `TEXT` | `?string` | |
| `DATE`, `DATETIME`, `TIMESTAMP` | `?string` | Napr. `"2024-03-15 14:30:00"`. Pri ukladaní použite rovnaký formát, napr. `date('Y-m-d H:i:s')`. |
| `TINYINT(1)` (logická hodnota) | `?int` | V DB je `0` alebo `1`. _Get_ metóda môže vracať `bool`, napr. `return $this->active === 1;` |

Ak stĺpec v DB môže obsahovať hodnotu `NULL`, atribút musí byť typu, ktorý `null` pripúšťa (napr. `?string`). Atribúty typu objekt (napr. `DateTime`)
framework do DB uložiť nevie.

## Atribúty, ktoré nie sú v databáze

Model môže obsahovať aj atribúty, ktoré nemajú zodpovedajúci stĺpec v DB tabuľke (napr. pomocné hodnoty). Framework ich pri načítaní ani ukladaní
nepoužije. Pozor však, ak sú `protected` alebo `public`, objavia sa v JSON reprezentácii modelu (pozri [Tvorba Web API](28-Tvorba-Web-API)).

## Väzba M:N

Väzbu „mnoho k mnohým“ (napr. príspevok môže mať viac štítkov a štítok môže byť pri viacerých príspevkoch) vytvoríte pomocou spojovacej tabuľky, ktorá
má vlastný model. Framework nepodporuje zložené primárne kľúče, preto aj spojovacia tabuľka musí mať vlastný primárny kľúč `id`:

```sql
CREATE TABLE `posttags`
(
    `id`     INT AUTO_INCREMENT PRIMARY KEY,
    `postId` INT NOT NULL,
    `tagId`  INT NOT NULL
);
```

Model `PostTag` (tabuľka `posttags`) bude mať atribúty `id`, `postId` a `tagId`. Štítky príspevku potom načítate takto:

```php
$tags = [];
foreach ($post->getAllRelated(PostTag::class) as $postTag) {
    $tags[] = $postTag->getOneRelated(Tag::class);
}
```

Viac o načítaní súvisiacich záznamov nájdete v článku [Načítanie dát do modelu](15-Načítanie-dát-do-modelu).

> __Poznámka:__ Model môže obsahovať aj statický atribút `$fillable` so zoznamom atribútov, ktoré je možné nastaviť z formulára metódou
> `setFromRequest()`. Pozri [Ukladanie modelu do DB](16-Ukladanie-modelu-do-DB).

## Práca s modelom v kontroléri

Všetky operácie s modelom by sa mali vykonávať v samostatnom kontroléri určenom pre daný model. Preto je napríklad vhodné, aby model `Post` mal svoj
kontrolér `PostController`, ktorý bude obsahovať všetku aplikačnú logiku spojenú s týmto modelom.

> __Poznámka:__ Nezabudnite, že aplikačnú logiku by ste mali v architektúre MVC vždy riešiť vo vrstve kontrolérov!
