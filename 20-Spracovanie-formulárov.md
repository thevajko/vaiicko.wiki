# Spracovanie formulárov

Formuláre sú hlavným spôsobom, ako používateľ do aplikácie zadáva dáta. V tejto kapitole si ukážeme celý postup od zobrazenia formulára, cez kontrolu
zadaných údajov, až po ich uloženie do databázy. Príklad nadväzuje na model `Post` z článku [Tvorba vlastných modelov](14-Tvorba-vlastných-modelov) a vytvára
kompletnú správu príspevkov (zoznam, pridanie, úprava a zmazanie).

## Postup spracovania formulára

1. Používateľ otvorí stránku s formulárom (akcia `add` alebo `edit`), kontrolér zobrazí prázdny, resp. predvyplnený formulár.
2. Používateľ formulár vyplní a odošle metódou _POST_ na akciu `save`.
3. Akcia `save` načíta údaje z formulára a skontroluje ich (validácia).
4. Ak údaje nie sú v poriadku, akcia znova zobrazí formulár s chybovými hláseniami a s údajmi, ktoré používateľ zadal (aby ich nemusel písať znova).
5. Ak sú údaje v poriadku, akcia ich uloží do databázy a __presmeruje__ používateľa na inú stránku (napr. zoznam príspevkov).

Posledný krok je dôležitý. Ak by akcia `save` po uložení priamo zobrazila pohľad, používateľ by obnovením stránky (F5) formulár odoslal znova a záznam
by sa uložil dvakrát. Tento postup sa nazýva _Post/Redirect/Get_.

## Kontrolér

```php
<?php

namespace App\Controllers;

use App\Models\Post;
use Framework\Core\BaseController;
use Framework\Http\HttpException;
use Framework\Http\Request;
use Framework\Http\Responses\Response;

class PostController extends BaseController
{
    public function index(Request $request): Response
    {
        return $this->html(['posts' => Post::getAll(orderBy: '`id` desc')]);
    }

    public function add(Request $request): Response
    {
        return $this->html(['post' => new Post(), 'errors' => []], 'form');
    }

    public function edit(Request $request): Response
    {
        $post = $this->getPostOr404((int)$request->value('id'));
        return $this->html(['post' => $post, 'errors' => []], 'form');
    }

    public function save(Request $request): Response
    {
        if (!$request->isPost()) {
            throw new HttpException(405); // Method Not Allowed
        }

        // nový príspevok, alebo úprava existujúceho?
        $id = (int)$request->post('id');
        $post = $id > 0 ? $this->getPostOr404($id) : new Post();
        $post->setText(trim((string)$request->post('text')));

        $errors = $this->validate($post);
        if (count($errors) > 0) {
            // znova zobrazíme formulár s chybami a zadanými údajmi
            return $this->html(['post' => $post, 'errors' => $errors], 'form');
        }

        $post->save();
        return $this->redirect($this->url('post.index'));
    }

    public function delete(Request $request): Response
    {
        if (!$request->isPost()) {
            throw new HttpException(405);
        }
        $post = $this->getPostOr404((int)$request->post('id'));
        $post->delete();
        return $this->redirect($this->url('post.index'));
    }

    private function getPostOr404(int $id): Post
    {
        $post = Post::getOne($id);
        if ($post === null) {
            throw new HttpException(404);
        }
        return $post;
    }

    private function validate(Post $post): array
    {
        $errors = [];
        if ($post->getText() === '') {
            $errors[] = 'Text príspevku nesmie byť prázdny.';
        } elseif (mb_strlen($post->getText()) > 1000) {
            $errors[] = 'Text príspevku môže mať najviac 1000 znakov.';
        }
        return $errors;
    }
}
```

Všimnite si niekoľko vecí:

* Akcie `add`, `edit` a `save` používajú __jeden spoločný pohľad__ `form.view.php` (druhý parameter metódy `html()`). Či ide o nový alebo existujúci
  príspevok, sa rozlišuje podľa skrytého poľa `id`.
* Pomocné metódy `getPostOr404()` a `validate()` sú `private`, aby ich nebolo možné zavolať ako akciu.
* Akcie `save` a `delete` menia dáta, preto ich je možné vykonať len metódou _POST_.

## Pohľad s formulárom

Pohľad `App/Views/Post/form.view.php`:

```php
<?php

/** @var \App\Models\Post $post */
/** @var string[] $errors */
/** @var \Framework\Support\LinkGenerator $link */
?>

<h1><?= $post->getId() ? 'Úprava príspevku' : 'Nový príspevok' ?></h1>

<?php if (count($errors) > 0) : ?>
    <div class="alert alert-danger">
        <?php foreach ($errors as $error) : ?>
            <div><?= e($error) ?></div>
        <?php endforeach ?>
    </div>
<?php endif ?>

<form method="post" action="<?= $link->url('post.save') ?>">
    <input type="hidden" name="id" value="<?= $post->getId() ?>">
    <div class="mb-3">
        <label for="text" class="form-label">Text</label>
        <textarea id="text" name="text" class="form-control" required
                  maxlength="1000"><?= e($post->getText()) ?></textarea>
    </div>
    <button type="submit" class="btn btn-primary">Uložiť</button>
    <a href="<?= $link->url('post.index') ?>" class="btn btn-secondary">Späť</a>
</form>
```

> __Pozor!__ Hodnoty vo formulári (atribút `value` a obsah `<textarea>`) vždy vypisujte cez funkciu `e()`. Inak by napr. úvodzovky v texte
> pokazili HTML kód formulára a otvorili cestu pre XSS útok.

## Zmazanie záznamu

Zmazanie je tiež zmena dát, preto by sa nemalo vykonávať obyčajným odkazom (metóda _GET_), ale malým formulárom. Odkazy totiž môže prehliadač alebo iný
program otvoriť aj bez vedomia používateľa. Pohľad `App/Views/Post/index.view.php`:

```php
<?php

/** @var \App\Models\Post[] $posts */
/** @var \Framework\Support\LinkGenerator $link */
?>

<a href="<?= $link->url('post.add') ?>" class="btn btn-success mb-3">Nový príspevok</a>

<?php foreach ($posts as $post) : ?>
    <div class="card mb-2">
        <div class="card-body">
            <p><?= e($post->getText()) ?></p>
            <a href="<?= $link->url('post.edit', ['id' => $post->getId()]) ?>" class="btn btn-sm btn-primary">Upraviť</a>
            <form method="post" action="<?= $link->url('post.delete') ?>" class="d-inline"
                  data-confirm="Naozaj chcete príspevok zmazať?">
                <input type="hidden" name="id" value="<?= $post->getId() ?>">
                <button type="submit" class="btn btn-sm btn-danger">Zmazať</button>
            </form>
        </div>
    </div>
<?php endforeach ?>
```

Potvrdenie pred zmazaním zabezpečí krátky JavaScript, ktorý môžete pridať do súboru `public/js/script.js`. Pri odoslaní formulára s atribútom
`data-confirm` zobrazí otázku a ak používateľ odpovie „Zrušiť“, formulár sa neodošle:

```javascript
document.addEventListener('submit', (event) => {
    const message = event.target.dataset.confirm;
    if (message && !confirm(message)) {
        event.preventDefault();
    }
});
```

> __Pozor!__ JavaScript priamo v HTML kóde (napr. atribút `onsubmit="..."` alebo `onclick="..."`) prestane fungovať, ak v aplikácii zapnete
> ochranu _Content Security Policy_ (pozri [Bezpečnosť](27-Bezpečnosť)). JavaScript preto vždy píšte do samostatných súborov.

## Validácia

Atribúty HTML formulára, ako `required`, `maxlength` alebo `type="email"`, zlepšujú pohodlie používateľa, ale __nenahrádzajú__ kontrolu na serveri.
Používateľ ich môže v prehliadači jednoducho obísť a poslať ľubovoľné dáta. Preto musí kontrolér vždy skontrolovať všetky údaje sám. Užitočné PHP funkcie:

| Kontrola | Príklad |
|---|---|
| Povinná hodnota | `trim($value) === ''` |
| Dĺžka textu (s diakritikou) | `mb_strlen($value) > 100` |
| Celé číslo | `filter_var($value, FILTER_VALIDATE_INT) === false` |
| E-mail | `filter_var($value, FILTER_VALIDATE_EMAIL) === false` |
| Hodnota z povoleného zoznamu | `!in_array($value, ['user', 'admin'], true)` |
| Formát (regulárny výraz) | `!preg_match('/^[0-9]{3} ?[0-9]{2}$/', $psc)` |
| Existencia odkazovaného záznamu | `Category::getOne($categoryId) === null` |

## Ďalšie prvky formulára

* __Zaškrtávacie pole__ (`<input type="checkbox" name="active" value="1">`) – ak nie je zaškrtnuté, prehliadač ho vôbec neodošle. Stav zistíte
  napr. takto: `$active = $request->post('active') !== null;`
* __Výber z viacerých možností__ (`<select name="category">`) – odošle sa hodnota atribútu `value` vybranej možnosti. Vždy skontrolujte, či je
  hodnota povolená.
* __Viacero hodnôt s rovnakým názvom__ – ak názov prvku končí `[]` (napr. `<input type="checkbox" name="tags[]" value="3">`), metóda `post('tags')`
  vráti pole všetkých zaškrtnutých hodnôt (alebo `null`, ak nie je zaškrtnutá žiadna).
* __Súbory__ – nahrávanie súborov je popísané v článku [Nahrávanie súborov](21-Nahrávanie-súborov).

## Oznámenie o úspešnom uložení

Po presmerovaní sa často zobrazuje krátka správa, napr. „Príspevok bol uložený“. Keďže presmerovanie je nová žiadosť, správu je potrebné preniesť cez
_session_. Postup je popísaný v článku [Session a cookies](22-Session-a-cookies).
