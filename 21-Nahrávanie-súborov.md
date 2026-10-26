# Nahrávanie súborov

Aplikácia často potrebuje, aby používateľ mohol nahrať súbor, napr. obrázok k príspevku alebo profilovú fotku. Framework na to poskytuje triedu
`Framework\Http\UploadedFile` a konfiguračné konštanty `UPLOAD_DIR` a `UPLOAD_URL`. Príklad nadväzuje na článok [Spracovanie formulárov](20-Spracovanie-formulárov)
a pridáva k príspevku obrázok.

## Príprava

1. Vytvorte adresár `public/uploads`, do ktorého sa budú súbory ukladať (zodpovedá konštante `UPLOAD_DIR`). Web server musí mať právo do neho zapisovať.
   V OS Linux mu ho môžete nastaviť napr. príkazom `chmod 777 public/uploads`.
2. Do tabuľky `posts` pridajte stĺpec na uloženie názvu súboru, napr. `` `image` VARCHAR(255) NULL ``, a do modelu `Post` atribút
   `protected ?string $image = null;` s _get_ a _set_ metódami.

> __Poznámka:__ Do databázy sa neukladá samotný súbor, ale len jeho názov. Súbor je uložený v adresári `public/uploads`.

> __Tip:__ Nahrané súbory zvyčajne nepatria do git repozitára. Môžete do súboru `.gitignore` pridať riadok `public/uploads/*`.

## Formulár

Formulár, ktorý odosiela súbory, musí mať metódu _POST_ a atribút `enctype="multipart/form-data"`. Bez neho prehliadač súbor neodošle:

```php
<form method="post" action="<?= $link->url('post.save') ?>" enctype="multipart/form-data">
    <input type="hidden" name="id" value="<?= $post->getId() ?>">
    <!-- ... ostatné prvky formulára ... -->
    <div class="mb-3">
        <label for="image" class="form-label">Obrázok</label>
        <input type="file" id="image" name="image" class="form-control" accept="image/jpeg,image/png,image/webp">
    </div>
    <button type="submit" class="btn btn-primary">Uložiť</button>
</form>
```

## Spracovanie v kontroléri

Nahraný súbor získate metódou `$request->file('image')`, ktorá vráti inštanciu triedy `UploadedFile` (alebo `null`, ak formulár taký prvok neobsahoval).
Trieda poskytuje tieto metódy:

| Metóda | Význam |
|---|---|
| `isOk()` | `true`, ak sa súbor nahral bez chyby. |
| `getError()` | Kód chyby (konštanty `UPLOAD_ERR_*`), napr. `UPLOAD_ERR_NO_FILE`, ak používateľ nevybral žiadny súbor. |
| `getErrorMessage()` | Popis chyby (v angličtine), alebo `null`, ak chyba nenastala. |
| `getName()` | Pôvodný názov súboru na počítači používateľa. |
| `getType()` | MIME typ súboru, ktorý poslal prehliadač (nedá sa mu veriť). |
| `getSize()` | Veľkosť súboru v bajtoch. |
| `getFileTempPath()` | Cesta k dočasnému súboru na serveri. |
| `store($cesta)` | Presunie súbor na zadané miesto. Vráti `true`, ak sa to podarilo. |

Úprava akcie `save` z článku o formulároch (pridané časti sú označené komentárom):

```php
    public function save(Request $request): Response
    {
        // ... načítanie príspevku a jeho údajov ako v článku Spracovanie formulárov ...
        $errors = $this->validate($post);

        // kontrola nahraného súboru
        $allowedTypes = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
        $file = $request->file('image');
        $hasFile = $file !== null && $file->getError() !== UPLOAD_ERR_NO_FILE;
        if ($hasFile) {
            if (!$file->isOk()) {
                $errors[] = 'Súbor sa nepodarilo nahrať: ' . $file->getErrorMessage();
            } elseif (!isset($allowedTypes[mime_content_type($file->getFileTempPath())])) {
                $errors[] = 'Povolené sú len obrázky JPG, PNG a WEBP.';
            } elseif ($file->getSize() > 2 * 1024 * 1024) {
                $errors[] = 'Obrázok môže mať najviac 2 MB.';
            }
        }

        if (count($errors) > 0) {
            return $this->html(['post' => $post, 'errors' => $errors], 'form');
        }

        // uloženie súboru s unikátnym názvom
        if ($hasFile) {
            $extension = $allowedTypes[mime_content_type($file->getFileTempPath())];
            $fileName = bin2hex(random_bytes(16)) . '.' . $extension;
            if (!$file->store(Configuration::UPLOAD_DIR . $fileName)) {
                throw new \Exception('Súbor sa nepodarilo uložiť.');
            }
            // zmazanie pôvodného obrázka pri úprave príspevku
            if ($post->getImage() !== null && is_file(Configuration::UPLOAD_DIR . $post->getImage())) {
                unlink(Configuration::UPLOAD_DIR . $post->getImage());
            }
            $post->setImage($fileName);
        }

        $post->save();
        return $this->redirect($this->url('post.index'));
    }
```

Na začiatok súboru kontroléra nezabudnite pridať `use App\Configuration;`.

Dôležité zásady:

* __Typ súboru zisťujte z jeho obsahu__ (funkcia `mime_content_type()`), nie z názvu súboru ani z metódy `getType()`. Obe hodnoty posiela prehliadač
  a používateľ ich môže podvrhnúť.
* __Súbor uložte pod vlastným, náhodným názvom__ s príponou podľa zisteného typu. Pôvodný názov môže obsahovať nebezpečné znaky alebo príponu `.php`,
  a dvaja používatelia môžu nahrať súbory s rovnakým názvom.
* Pri zmazaní záznamu (akcia `delete`) zmažte aj súbor, napr. funkciou `unlink()`.
* Ak formulár obsahuje chyby a zobrazí sa znova, používateľ musí súbor vybrať znova (prehliadač hodnotu poľa typu `file` nezachová).

## Zobrazenie nahraného súboru

URL adresu nahraného súboru vytvoríte metódou `asset()`:

```php
<?php if ($post->getImage() !== null) : ?>
    <img src="<?= $link->asset('uploads/' . $post->getImage()) ?>" alt="Obrázok príspevku" class="img-fluid">
<?php endif ?>
```

> __Poznámka:__ Konfiguračná konštanta `UPLOAD_URL` (`/uploads/`) obsahuje URL adresu adresára s nahranými súbormi. Funguje však len vtedy, ak aplikácia
> beží v koreňovom adresári web servera (napr. v _Docker_ konfigurácii). Metóda `asset()` funguje vždy.

## Obmedzenia

* PHP štandardne obmedzuje veľkosť nahrávaného súboru (nastavenie `upload_max_filesize`, zvyčajne 2 MB) a celej žiadosti (`post_max_size`, zvyčajne 8 MB).
  Ak je súbor väčší ako `upload_max_filesize`, metóda `isOk()` vráti `false`. Ak je väčšia celá žiadosť, PHP zahodí __všetky__ údaje z formulára a
  metóda `$request->post()` vráti prázdne pole.
* Framework nepodporuje viac súborov v jednom prvku formulára (`<input type="file" name="images[]" multiple>`). Ak potrebujete nahrať viac súborov,
  použite viac prvkov s rôznymi názvami.
