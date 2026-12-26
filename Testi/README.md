# Avtomatizirani Playwright testi (`PETRIČ.KALKULACIJE2`)

Ti testi odprejo celoten program (`PETRIČ.KALKULACIJE2.html`) v pravem brskalniku Chromium prek Playwrighta, klikajo po zavihkih, izbirajo vrednosti v spustnih seznamih, vnašajo dimenzije, naklade in cene ter preverjajo, da izračuni, dodelave, košarica in vsi moduli delujejo brez napak.

Testi zaženejo svoj lokalni testni HTTP strežnik v pomnilniku, zato **ne spreminjajo** vaših pravih shranjenih projektov, Word dokumentov ali zaloge na portu `8095`.

## Zagon vseh testov
- V mapi `Testi` zaženite **`run_tests.bat`** (hiter tek v ozadju / headless)
- Ali **`run_tests_headed.bat`** (odpre pravi brskalnik, da vidite klike v živo)
- Ali iz terminala v mapi `Testi`:
  ```powershell
  python -m pytest
  ```
- Zagon samo ene datoteke (npr. samo POLA ali samo KUVERTE):
  ```powershell
  python -m pytest test_pola.py
  python -m pytest test_kuverte.py
  ```

## Struktura datotek
- `test_shell.py` — glavni okvir (`PETRIČ.KALKULACIJE2.html`), preklop vseh 12 zavihkov, tema, `NOV IZRAČUN`
- `test_pola.py` — kalkulator **POLA** (`pola2.html`)
- `test_blok.py` — kalkulator **BLOK** (`blok2.html`)
- `test_brosura.py` — kalkulator **BROŠURA** (`brosura2.html`)
- `test_tenovis.py` — kalkulator **TENOVIS** (`TENOVIS2.html`)
- `test_krka.py` — modul **KRKA** (`krka2.html`)
- `test_kuverte.py` — kalkulator **KUVERTE** (`kuverte2.html`)
- `test_etikete.py` — kalkulator **ETIKETE** (`etikete2.html`)
- `test_koledar.py` — kalkulator **KOLEDARJI** (`koledar2.html`)
- `test_zaloga.py` — **ZALOGA** (`ZALOGA_MATERIALA v32.html`)
- `test_tools_sorte_pakiranje_voda.py` — **SORTE NA POLO**, **ŠKATLE & PALETE** in **VODA DN**
