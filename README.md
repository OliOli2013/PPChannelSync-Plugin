# PP Channel Sync 2.2.0

[Wydanie 2.2.0 · 29.12.2026](https://aio-iptv-projekt.pages.dev/plugin-pp-channel-sync) · [Archiwum dokumentacji](docs/archive/README.md)

**PP Channel Sync** to wtyczka Enigma2 służąca do bezpiecznej korekty parametrów kanałów satelitarnych oraz dopisywania pewnych nowych kanałów do istniejących bukietów użytkownika.

Autor **Paweł Pawełek**  
Kontakt: **aio-iptv@wp.pl**

## Zasady działania

- wybór jednej, dwóch lub większej liczby pozycji orbitalnych;
- osobna analiza każdej zaznaczonej satelity;
- wykrywanie satelitów z bukietów, `lamedb`/`lamedb5` i konfiguracji głowic;
- korekta istniejących wpisów DVB-S/DVB-S2 bez zmiany ich kolejności;
- dopisywanie nowych kanałów wyłącznie na końcu pewnie dopasowanego, istniejącego bukietu;
- jeden czytelny blok `nowe kanały - PP Channel Sync` w każdym zmienionym bukiecie;
- brak automatycznego usuwania kanałów;
- zachowanie nazw oraz układu bukietów użytkownika;
- aktualizacja podpisu i daty na dole widoku bukietów;
- natywna obsługa `lamedb /4/` i `lamedb5 /5/`;
- pełna kopia bezpieczeństwa i automatyczny rollback po błędzie zapisu;
- zgodność z Enigma2 Python 2.7 oraz Python 3.

## Raport nazw i zmian AIO • 2.2.0

1. Wybierz pozycje orbitalne i przejdź do **Raport nazw i zmian AIO**. Otwórz tę opcję przyciskiem OK. Porównanie nazw DVB-S z lokalnych bukietów odbywa się w tle, niezależnie od trybu korekty. Pozycje IPTV, naziemne i kablowe są pomijane.
2. Żółty przełącza wszystkie wpisy, możliwe zmiany, inne nazwy, niejednoznaczne, dopasowane i nierozpoznane stacje. Wybierz pozycję i naciśnij OK, aby zobaczyć identyfikator, dostępne aliasy, datę zakończenia lub następcę. Nie każdy wpis zawiera te informacje.
3. Zielony **wewnątrz raportu** zapisuje pełne zestawienie ze wszystkich filtrów w `/tmp/ppchannelsync_aio.txt`. Plik jest lokalny, nie jest automatycznie dołączany do paczki wsparcia. EXIT wraca do menu.

Podobna nazwa może dotyczyć innego kraju lub wersji regionalnej. Informacja o zamknięciu stacji dotyczy rekordu w katalogu. Nie jest potwierdzeniem wyłączenia emisji DVB-S. Raport nie modyfikuje bukietów, parametrów transponderów ani plików lamedb. Tradycyjna synchronizacja ma własne źródła i działa niezależnie od raportu.

Pobieranie bazy AIO wymaga HTTPS z weryfikacją certyfikatów. Porównanie odbywa się na tunerze, bez wysyłania list. Kopia w katalogu tymczasowym jest używana przez dobę, a w razie awarii pobrania do siedmiu dni, jeśli nadal jest dostępna.

## OpenPLi 10 w wersji 2.1.3

Na ekranie głównym przycisk OK uruchamia podświetloną funkcję. W wyborze satelitów przełącza zaznaczenie przy bieżącej pozycji. Po zmianie trybu kursor pozostaje na tym samym wierszu. Samo otwarcie wtyczki nie zapisuje ustawień.

Synchronizacja czyta wszystkie transpondery z list w formacie /4/ i zachowuje separator po każdym nowym wpisie. Typ usługi jest zapisany dziesiętnie w obu bazach Enigma2. Przykładowo typ 25 w bazie odpowiada polu 19 w referencji kanału.

[Instrukcja testu po aktualizacji](README_TEST.md)

## Poprawki 2.1.2

- Wtyczka i instalator wymagają połączenia HTTPS z weryfikacją certyfikatu oraz poprawnej sumy SHA-256 pakietu.
- Na systemach z opkg instalowany jest plik IPK, a na systemach z dpkg plik DEB.
- Aktualizator odrzuca błędne adresy i usuwa pliki tymczasowe po instalacji.

## Poprawki 2.1.1

- istniejące, niestandardowe wpisy techniczne używane przez niektóre listy i obrazy Enigma2 są zachowywane bez zmian;
- synchronizacja nie jest już przerywana przez lokalne wpisy typu `1:0:0:1E:0:0:0:0:0:0:`;
- rygorystyczna walidacja obejmuje wyłącznie wpisy utworzone lub zmienione przez PP Channel Sync;
- nadal blokowane są nowe, niepoprawne referencje i surowe rekordy `lamedb`;
- manifest aktualizacji jest zgodny zarówno ze starszym aktualizatorem 1.x, jak i z wydaniami 2.x;
- instalacja usuwa stare pliki `pyc/pyo` i pamięć `__pycache__`, aby system nie uruchamiał poprzedniego kodu.

## Co zmieniono w 2.1.0

W 2.0.x silnik był zbyt mocno ograniczony i nie wykonywał dwóch funkcji znanych z wcześniejszych wydań. W 2.1.0 przywrócono je w bezpiecznej formie:

- nowe kanały są wykrywane na podstawie bukietów z bazy kontrolnej i dopisywane na dół odpowiadającego im bukietu;
- kanały z wcześniejszego bloku wtyczki są zachowywane i nie są dublowane przy kolejnej synchronizacji;
- jeżeli użytkownik przeniesie kanał z bloku do zwykłej części bukietu, wtyczka nie dopisze jego kopii;
- usuwane są stare podpisy twórcy listy zapisane jako markery, a na dole `bouquets.tv` pojawia się aktualna data i `@ PP Channel Sync`;
- obsługa wielu satelitów obejmuje także wykrywanie nowych kanałów osobno dla każdej pozycji.

## Instalacja

Na OpenPLi 10 pobierz [pakiet IPK 2.2.0](packages/enigma2-plugin-extensions-ppchannelsync_2.2.0_all.ipk) i [sumę SHA-256](packages/enigma2-plugin-extensions-ppchannelsync_2.2.0_all.ipk.sha256). Skopiuj oba pliki do katalogu /tmp tunera i uruchom w terminalu

```sh
cd /tmp &&
sha256sum -c enigma2-plugin-extensions-ppchannelsync_2.2.0_all.ipk.sha256 &&
opkg install /tmp/enigma2-plugin-extensions-ppchannelsync_2.2.0_all.ipk &&
opkg status enigma2-plugin-extensions-ppchannelsync
```

W wyniku sprawdź wersję 2.2.0 i stan „install user installed” lub „install ok installed”. Dla obrazów z dpkg dostępny jest [pakiet DEB](packages/enigma2-plugin-extensions-ppchannelsync_2.2.0_all.deb) wraz z [sumą SHA-256](packages/enigma2-plugin-extensions-ppchannelsync_2.2.0_all.deb.sha256).

Możesz też pobrać [installer.sh](installer.sh) do /tmp i wykonać polecenie „sh /tmp/installer.sh”. Skrypt dobiera format, sprawdza pobraną paczkę i potwierdza stan instalacji. Po powodzeniu uruchom ponownie GUI Enigma2.

## Raporty

Przed publicznym udostępnieniem raportu lub paczki wsparcia sprawdź ich zawartość. Nie dołączaj prywatnych adresów strumieni ani danych logowania.

- raport nazw AIO (po ręcznym zapisie): `/tmp/ppchannelsync_aio.txt`
- raport główny: `/tmp/ppchannelsync_report.txt`
- raport techniczny: `/tmp/ppchannelsync_details.txt`
- raport błędu: `/tmp/ppchannelsync_error.txt`
- diagnostyka: `/tmp/ppchannelsync_diagnostics.txt`
- paczka wsparcia: `/tmp/ppchannelsync_support.zip`
- kopie: `/etc/enigma2/ppchannelsync_backups/`
