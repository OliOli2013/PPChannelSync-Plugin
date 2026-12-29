# Test PP Channel Sync 2.2.0 na OpenPLi 10

Przed zmianami zachowaj własną kopię ustawień i list kanałów. Próbę zapisu przeprowadź na liście testowej.

1. Zainstaluj IPK, sprawdź wersję i stan w opkg, a następnie uruchom ponownie GUI. W menu wtyczek otwórz PP Channel Sync i sprawdź numer wersji 2.2.0.
2. Żółtym przyciskiem otwórz wybór satelitów. Przejdź do drugiej pozycji i naciśnij OK. Upewnij się, że zmieniło się zaznaczenie tylko tej pozycji. Zapisz wybór zielonym przyciskiem.
3. W wierszu „Tryb pracy” ustaw „Raport bez zapisu”. Kursor powinien pozostać w tym wierszu. Przejdź do „Sprawdź listę”, naciśnij OK i potwierdź sprawdzenie.
4. Sprawdź, czy raport pokazuje osobny wynik oraz liczbę nowych kanałów dla każdej pozycji.
5. Ustaw `Bezpieczna korekta` i uruchom ponownie.
6. Otwórz bukiety, które mają odpowiedniki w bazie kontrolnej.
7. Nowe kanały powinny znajdować się na samym dole pod markerem `nowe kanały - PP Channel Sync`.
8. Na dole widoku listy bukietów powinny być aktualna data i wpis `@ PP Channel Sync`.
9. Uruchom korektę drugi raz. Kanały i markery nie mogą się zdublować.
10. W razie problemu wybierz „Przygotuj raport do wysłania”. Przed udostępnieniem pliku /tmp/ppchannelsync_support.zip sprawdź zawartość pod kątem danych prywatnych.

## Niezależny test AIO

Wybierz pozycje orbitalne. Porównaj sumy plików lamedb i bukietów przed i po otwarciu raportu AIO. Sprawdź każdy filtr, szczegóły wpisu, wyjście podczas ładowania i zapis zielonym przyciskiem. Zweryfikuj, że w `/tmp/ppchannelsync_aio.txt` nie ma adresów strumieni. Dla trybu offline odłącz sieć przy pustej pamięci podręcznej i sprawdź komunikat błędu bez zmian w ustawieniach DVB.

## Testy programowe

W głównym katalogu repozytorium wykonaj

```sh
set -e
for test in tests/test*.py; do python3 -B "$test"; done
sh tests/test_installer.sh
(cd packages && sha256sum -c *2.2.0_all.*.sha256)
```

Testy w repozytorium wykorzystują lokalne dane DVB i atrapy urządzenia oraz menedżerów pakietów. Nie wykonują instalacji na tunerze. Kontrolują wybór wiersza, obsługę pilota, zapis obu formatów baz, tworzenie i odtwarzanie kopii oraz odrzucanie pakietu przy złej sumie, wersji lub niepełnej instalacji.

Punkty odniesienia w źródłach OpenPLi 10

- [MenuList i metody odczytu bieżącej pozycji](https://github.com/OpenPLi/enigma2/blob/release-10.0/lib/python/Components/MenuList.py)
- [Odczyt i zapis baz usług w eDVBDB](https://github.com/OpenPLi/enigma2/blob/release-10.0/lib/dvb/db.cpp#L764)
- [Format pakietów opkg-build](https://github.com/OpenPLi/openpli-oe-core/blob/release-10.0/meta-openpli/recipes-devtools/opkg/opkg-tools/opkg-build)
