# Autentifikácia

Framework poskytuje základnú implementáciu autentifikácie, dokonca je k dispozícii aj pohľad s prihlasovacím formulárom a pohľad, ktorý sa zobrazí po
odhlásení. Vývojár si môže vzhľad a spôsob overovania identity prispôsobiť podľa svojich potrieb.

## Pohľady pre autentifikáciu

V adresári `App/Views/Auth` sa nachádzajú dva pohľady: `login.view.php` a `logout.view.php`. Keďže pri prihlasovaní nepotrebujeme mať menu, pohľady používajú
iné rozloženie stránky, čo je vidieť z volania `$view->setLayout('auth');`. Tieto pohľady, podobne ako ostatné, používajú Bootstrap na zobrazenie formulára.
Vzhľad formulára si môžete upraviť podľa svojich potrieb. Ak chcete na prihlasovanie používať svoju vlastnú akciu, môžete v konfigurácii nastaviť jej URL
adresu (konštanta `App\Configuration::LOGIN_URL`).

## Implementácia autentifikácie

V triede konfigurácie aplikácie `App\Configuration` sa nachádza konštanta `AUTH_CLASS`, ktorá určuje, ktorá trieda sa použije pri autentifikácii. Vzorová
jednoduchá autentifikácia je implementovaná v triede `Framework\Auth\DummyAuthenticator`. Táto trieda je potomkom abstraktnej triedy
`Framework\Auth\SessionAuthenticator`, ktorá implementuje rozhranie `Framework\Core\IAuthenticator` a stará sa o uloženie prihláseného používateľa do
_session_, jeho odhlásenie aj o jeho získanie zo _session_. Autentifikácia v triede `DummyAuthenticator` je veľmi jednoduchá, overuje len používateľa _admin_
a správne heslo je _admin_.

Ak si chcete implementovať vlastný spôsob autentifikácie, napr. overovanie používateľa v databáze, stačí vytvoriť potomka triedy `SessionAuthenticator`
a implementovať jedinú metódu `authenticate()`. Tá pri úspešnom overení vráti objekt reprezentujúci identitu používateľa (musí implementovať rozhranie
`Framework\Core\IIdentity`, ktoré vyžaduje metódu `getName()`), inak vráti `null`. Identitou môže byť napr. priamo váš model používateľa:

```php
<?php

namespace App\Auth;

use App\Models\User;
use Framework\Auth\SessionAuthenticator;
use Framework\Core\IIdentity;

class DbAuthenticator extends SessionAuthenticator
{
    protected function authenticate(string $username, string $password): ?IIdentity
    {
        $user = User::getAll('`login` = ?', [$username])[0] ?? null;
        if ($user !== null && password_verify($password, $user->getPasswordHash())) {
            return $user; // trieda User musí implementovať rozhranie IIdentity
        }
        return null;
    }
}
```

Na záver nezabudnite v konfigurácii nastaviť svoju novú triedu ako tú, ktorá sa bude používať v aplikácii:

```php
public const AUTH_CLASS = \App\Auth\DbAuthenticator::class;
```

> __Poznámka:__ Pri úspešnom prihlásení sa do _session_ uloží celý objekt identity, ktorý vrátila metóda `authenticate()`. Ak potrebujete v aplikácii ďalšie
> údaje o prihlásenom používateľovi (napr. jeho `id` alebo rolu), stačí ich pridať ako atribúty a metódy do triedy identity.

## Použitie autentifikácie v pohľadoch

Ak je používateľ prihlásený, jeho údaje sú uložené v _session_ a môžete túto informáciu využiť na posúdenie, či má prístup ku konkrétnym akciám aplikácie,
alebo na rozhodovanie, ktoré časti používateľského rozhrania majú byť používateľovi zobrazené (napr. niektoré položky v menu, tlačidlá a pod). V každom pohľade
je k dispozícii premenná `$user`, ktorá obsahuje inštanciu triedy `Framework\Auth\AppUser`. Veľmi často budete používať volanie `$user->isLoggedIn()`, ktoré
Vám vráti informáciu, či je používateľ prihlásený (`true`), alebo nie (`false`), a `$user->getName()`, ktoré vráti meno prihláseného používateľa. Na základe
tejto informácie môžete obmedziť zobrazovanie tých častí používateľského rozhrania, ktoré majú zostať skryté, napr. neprihláseným používateľom.

```php
<?php if ($user->isLoggedIn()) : ?>
    Prihlásený používateľ: <?= $user->getName() ?>
<?php endif ?>
```

Objekt `$user` prepošle volanie ostatných metód identite prihláseného používateľa, takže ak má vaša trieda identity napr. metódu `getRole()`, môžete
volať priamo `$user->getRole()`. Samotnú identitu získate metódou `$user->getIdentity()`.

> __Poznámka:__ Nezabudnite na začiatku každého pohľadu uviesť dokumentačný komentár `/** @var \Framework\Auth\AppUser $user */`, aby vám vývojové prostredie
> bolo schopné pomáhať s názvami metód a nepodčiarkovalo Vám `$user` ako neznámu premennú.

## Použitie autentifikácie v kontroléroch

Podobne ako v pohľadoch, aj v kontroléroch je možné overovať, či je používateľ prihlásený. Zvyčajne je potrebné zabezpečiť, aby niektoré akcie neboli
dostupné pre neprihláseného používateľa. V kontroléri je dostupný atribút `$this->user` (inštancia triedy `AppUser`) s rovnakými metódami ako premenná `$user`
v pohľadoch. Samotný autentifikátor (napr. na prihlásenie alebo odhlásenie používateľa) získate cez inštanciu aplikácie:

```php
$authenticator = $this->app->getAuthenticator();
```

Prístup pre prihláseného používateľa môžete riešiť v metóde príslušnej akcie, alebo v spoločnej metóde `authorize()`, ktorá sa volá pred každou akciou.
Metóda je implementovaná v predkovi `Framework\Core\BaseController` (štandardne povolí všetky akcie) a vo svojom kontroléri si ju môžete prekryť. Metóda
ako parametre dostane žiadosť a názov akcie a postupne môžete implementovať jednotlivé obmedzenia pre príslušné akcie, prípadne naraz pre všetky akcie
kontroléra, ako je ukázané na nasledujúcom príklade:

```php
public function authorize(Request $request, string $action): bool
{
    return $this->user->isLoggedIn();
}
```

Návratová hodnota metódy bude `true` alebo `false`, podľa toho, či sa akcia (všetky akcie) majú vykonať, alebo nie. Ak sa neprihlásený používateľ pokúsi
pristúpiť na akciu, ktorá nie je povolená, framework ho presmeruje na stránku s prihlásením. Ak je používateľ prihlásený a akcia mu nie je povolená, framework
vráti chybu _403 - Forbidden_.
