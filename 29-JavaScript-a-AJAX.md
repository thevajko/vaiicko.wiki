# JavaScript a AJAX

Pomocou JavaScriptu môže stránka komunikovať so serverom bez toho, aby sa celá znova načítala (tento prístup sa nazýva _AJAX_). Serverová časť je
popísaná v článku [Tvorba Web API](28-Tvorba-Web-API), táto kapitola sa venuje strane klienta.

## Kam umiestniť JavaScript a CSS

Statické súbory patria do adresára `public`: JavaScript do `public/js`, štýly do `public/css`. Obe rozloženia frameworku už načítavajú súbory
`public/js/script.js` a `public/css/styl.css`, do ktorých môžete písať kód spoločný pre celú aplikáciu.

Skript potrebný len na jednej stránke môžete načítať priamo v pohľade:

```php
<script src="<?= $link->asset('js/posts.js') ?>" defer></script>
```

> __Pozor!__ Súbor `script.js` sa v rozložení načítava v hlavičke stránky, teda skôr, ako prehliadač spracuje jej obsah. Kód, ktorý pracuje s prvkami
> stránky, preto spúšťajte až po jej načítaní, napr. `document.addEventListener('DOMContentLoaded', () => { ... });`, alebo pri vlastných skriptoch
> použite atribút `defer`.

> __Pozor!__ JavaScript zapisujte do samostatných súborov, nie priamo do HTML kódu (značky `<script>` s kódom, atribúty `onclick="..."`,
> `onsubmit="..."` a pod.). Takýto kód prestane fungovať, ak v aplikácii zapnete ochranu _Content Security Policy_, ktorá je proti útokom XSS
> veľmi účinná. Udalosti obsluhujte metódou `addEventListener()`:
>
> ```javascript
> document.getElementById('save-button').addEventListener('click', () => { ... });
> ```
>
> Pri zapnutej ochrane sú zakázané aj volania `fetch()` na iné servery a skripty z iných serverov ako `cdn.jsdelivr.net`, pokiaľ ich v pravidlách
> nepovolíte. Podrobnosti sú v článku [Bezpečnosť](27-Bezpečnosť).

## URL adresy pre JavaScript

URL adresy nepíšte v JavaScripte ručne. Vytvorte ich v pohľade metódou `$link->url()` a skriptu ich odovzdajte cez atribút `data-`:

```php
<div id="posts" data-url="<?= $link->url('postApi.index') ?>"
     data-create-url="<?= $link->url('postApi.create') ?>"></div>
```

```javascript
const postsElement = document.getElementById('posts');
const url = postsElement.dataset.url;             // ?c=postApi
const createUrl = postsElement.dataset.createUrl; // ?c=postApi&a=create
```

## Načítanie dát zo servera

Na komunikáciu so serverom použite funkciu `fetch()`:

```javascript
async function loadPosts(url) {
    const response = await fetch(url, {
        headers: {'Accept': 'application/json'}
    });
    if (!response.ok) {
        throw new Error(`Server vrátil chybu ${response.status}`);
    }
    return await response.json(); // pole objektov, napr. [{id: 1, text: "..."}, ...]
}
```

> __Pozor!__ Hlavičku `Accept` nastavte presne na hodnotu `application/json`. Podľa nej framework spozná, že klient chce prípadnú chybu dostať vo formáte
> JSON, a nie ako HTML stránku.

## Odoslanie dát vo formáte JSON

```javascript
async function createPost(url, text) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        body: JSON.stringify({text: text})
    });
    if (!response.ok) {
        const error = await response.json(); // {code: 422, status: "Text must have 1 to 1000 characters"}
        throw new Error(error.status);
    }
    return await response.json();
}
```

Rovnako sa posielajú aj žiadosti metódami `PUT` a `DELETE`, stačí zmeniť hodnotu `method`. Pri metóde `DELETE` sa telo žiadosti zvyčajne neposiela,
identifikátor záznamu je súčasťou URL adresy.

## Odoslanie formulára

Ak chcete odoslať bežný HTML formulár bez znovunačítania stránky (napr. aj so súbormi), použite objekt `FormData`. Na serveri sú potom údaje dostupné
rovnako ako pri bežnom odoslaní formulára, metódami `$request->post()` a `$request->file()`:

```javascript
document.getElementById('post-form').addEventListener('submit', async (event) => {
    event.preventDefault(); // zabráni bežnému odoslaniu formulára
    const form = event.target;
    const response = await fetch(form.action, {
        method: 'POST',
        headers: {'Accept': 'application/json'},
        body: new FormData(form)
    });
    // akcia, ktorá formulár spracuje, by mala vrátiť JSON (napr. $this->json(...)), nie presmerovanie
    // ... spracovanie odpovede
});
```

## Zobrazenie dát na stránke

Dáta zo servera vkladajte do stránky cez vlastnosť `textContent`, nie `innerHTML`. Vlastnosť `innerHTML` by text interpretovala ako HTML kód a umožnila
by XSS útok (pozri [Bezpečnosť](27-Bezpečnosť)):

```javascript
function renderPosts(element, posts) {
    element.replaceChildren();
    for (const post of posts) {
        const div = document.createElement('div');
        div.className = 'card card-body mb-2';
        div.textContent = post.text;
        element.appendChild(div);
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    const element = document.getElementById('posts');
    try {
        renderPosts(element, await loadPosts(element.dataset.url));
    } catch (e) {
        element.textContent = 'Príspevky sa nepodarilo načítať: ' + e.message;
    }
});
```

## Prihlásenie a AJAX

Žiadosti odoslané funkciou `fetch()` na rovnaký server automaticky obsahujú cookie so _session_, takže server vie, ktorý používateľ je prihlásený.
Ak akcia vyžaduje prihlásenie, vráťte z nej pri neprihlásenom používateľovi chybu _401_ (pozri príklad v článku [Tvorba Web API](28-Tvorba-Web-API)),
nie presmerovanie. Funkcia `fetch()` totiž presmerovanie automaticky nasleduje a namiesto JSON by dostala HTML prihlasovaciu stránku.

> __Tip:__ Ak vám AJAX volanie nefunguje, otvorte vývojárske nástroje prehliadača (F12) a na karte _Network_ (Sieť) si pozrite odoslanú žiadosť a odpoveď
> servera. Pozri aj [Ladenie aplikácie](24-Ladenie-aplikácie).
