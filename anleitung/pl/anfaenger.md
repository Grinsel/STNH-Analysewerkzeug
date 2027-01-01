# A.R.G.U.S. dla początkujących

A.R.G.U.S. (Automated Report Generator & Unified Scanner) pomaga ci zgłaszać błędy w modzie Star Trek: New Horizons (STNH) do gry Stellaris. Opisujesz, co się stało, a narzędzie robi z tego gotowe zgłoszenie. W modzie, grze i zapisach niczego nie zmienia. Potrzebujesz Windows, Stellaris, moda i Discord.

## 1. Pobieranie i uruchamianie

Najprościej jest z gotową paczką, nie musisz wtedy niczego instalować:

1. Otwórz [stronę z gotowymi paczkami](https://github.com/Spock55000/STNH-ARGUS/releases/latest) i pobierz `ARGUS_….zip`.
2. Kliknij plik prawym przyciskiem i wybierz „Wyodrębnij wszystkie …”. Wskaż folder w swoich Dokumentach, a nie „Program Files”: tam narzędzie nie może niczego zapisywać.
3. W folderze ARGUS kliknij dwukrotnie `_ARGUS_START.bat`, pierwszy plik pod folderami. Windows może poprosić o potwierdzenie, bo plik nie jest podpisany.

Nowe wersje pobierzesz później w **⚙ Ustawienia**, w części „Konserwacja”, przyciskiem **⬆ Sprawdź, czy jest nowa wersja …**. Twoje zgłoszenia zostają.

Jeśli nie ma tam jeszcze paczki albo chcesz użyć własnego Pythona:

1. Otwórz [stronę narzędzia](https://github.com/Spock55000/STNH-ARGUS), kliknij „Code”, a potem „Download ZIP”.
2. Kliknij plik prawym przyciskiem i wybierz „Wyodrębnij wszystkie …”. Wskaż folder, w którym możesz zapisywać, na przykład w swoich Dokumentach.
3. W nowym folderze kliknij dwukrotnie `Starten.bat`.
4. Jeśli brakuje darmowego programu Python, okno to powie i po naciśnięciu klawisza otworzy właściwą stronę. Zainstaluj Python 3.12 lub nowszy. Jeśli instalator pyta o „Add python.exe to PATH”, zaznacz to pole. Potem jeszcze raz kliknij dwukrotnie `Starten.bat`.

## 2. Który poziom jest dla mnie?

Przy pierwszym uruchomieniu zobaczysz trzy karty:

- **Początkujący**: zgłaszanie błędów krok po kroku. Kliknij **Zacznij tutaj**.
- **Zaawansowany**: samodzielne szukanie i zarządzanie wieloma zgłoszeniami ([instrukcja](fortgeschritten.md)).
- **Ekspert**: do szukania błędów w kodzie, potrzebuje dodatkowych programów ([instrukcja](experte.md)).

![Pierwsze uruchomienie: „Welcome to A.R.G.U.S.” z trzema kartami Beginner, Advanced i Expert, przycisk „Start here” jest wyróżniony](../en/bilder/anfaenger_1.png)

Poziom możesz zmienić w każdej chwili przyciskiem w prawym górnym rogu, na którym widnieje twój poziom. Twoje zgłoszenie zostaje. Język jest taki jak w Windows, a przestawisz go w prawym górnym rogu.

Potem widzisz **🏠 Start** z trzema kartami: **🐞 Zgłoś błąd**, **📋 Moje zgłoszenia** i **❓ W skrócie**. Pod nimi widać, co na ciebie czeka.

![Strona startowa dla początkujących: trzy karty, pod nimi „Kontynuuj” i „Czeka na ciebie” z pytaniem od zespołu](../en/bilder/anfaenger_7.png)

Moda i Stellaris narzędzie szuka samo, nigdy nie pyta cię o folder. Bierze wersję włączoną w launcherze Stellaris, w przeciwnym razie betę, a w przeciwnym razie wersję ze Steam Workshop. Jeśli nie wiadomo, czym jest twój folder, pyta raz, dwoma przyciskami: **Ze Steam Workshop** albo **Beta od zespołu**. Jeśli STNH w ogóle brakuje, zasubskrybuj moda w Steam Workshop, a potem kliknij **↻ Szukaj ponownie**.

## 3. Twoje pierwsze zgłoszenie

Kliknij **🐞 Zgłoś błąd**. **Dalej ▶** przechodzi do następnego z czterech kroków, a **◀ Wstecz** do poprzedniego.

### Krok 1: Co się stało?

1. **Krótki tytuł**: na przykład „Event window shows no empire name”.
2. Poniżej napisz, co się stało i jakiego efektu można było oczekiwać. Pisz po angielsku, bo forum jest po angielsku. Teksty z gry w cudzysłowie mogą zostać w twoim języku.
3. **ID wydarzenia lub tekst z gry**: wystarczy nagłówek okna wydarzenia. ID wydarzenia to jego numer. Niżej jest napisane, jak go wyświetlić.
4. „Ostatnia akcja”: twoje ostatnie działanie tuż przed błędem.
5. Obraz: w grze naciśnij Win + Shift + S, wybierz obszar, a potem kliknij tutaj **📋 Obraz ze schowka**.

![Wypełniony krok 1: tytuł „Event window shows no empire name”, dwa zdania opisu po angielsku, załączony jest jeden obraz](../en/bilder/anfaenger_2.png)

### Krok 2: Co znaleziono

Narzędzie szuka wydarzenia (event), najnowszego zapisu, wersji i pliku `error.log`, czyli listy błędów Stellaris. Jeśli pasuje kilka wydarzeń, kliknij jedno z nich. Jeśli nie znajdzie żadnego, nic się nie stało. Zły zapis? Użyj **Wybierz inny zapis …**.

![Krok 2 po wyszukiwaniu: wiersze ze znacznikami dla wydarzenia, zapisu, wersji, error.log i zrzutu ekranu, pod nimi lista z dwoma pasującymi wydarzeniami](../en/bilder/anfaenger_3.png)

### Krok 3: Sprawdź zgłoszenie

Uzupełnij imperium, rok i mapę, jeśli ich brakuje. Na dole jest post, a nad nim sygnalizator. Pomarańczowy: brakuje czegoś koniecznego albo został jeszcze tekst po niemiecku. Szary: brakuje czegoś przydatnego. Zielony: gotowe. Jeśli brakuje wersji moda, pojawi się na nią pole. Wersja jest widoczna w menu głównym gry. Narzędzie nie sprawdza, co widać na twoim obrazie.

![Krok 3 z zielonym sygnalizatorem: imperium, rok i mapa są wypełnione, pod nimi gotowy post po angielsku](../en/bilder/anfaenger_4.png)

### Krok 4: Na Discord

1. Otwórz forum błędów przyciskiem u góry okna. To twój pierwszy raz na serwerze Discord moda? Najpierw **↗ Zaproszenie na serwer Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Naciśnij duży przycisk i wklej w Discordzie szukane słowa skrótem Ctrl + V. Jeśli ten błąd już tam jest, odpowiedz pod nim, zamiast zgłaszać go od nowa.
3. Naciskaj przycisk ponownie i wklejaj: najpierw tytuł, potem tekst, na końcu załączniki. Przycisk zawsze mówi, co jest teraz.
4. Wybierz w Discordzie tagi (słowa kluczowe), które przycisk wymienia na końcu, i wyślij post.
5. Kliknij swój post prawym przyciskiem i wybierz „Kopiuj link”. Wklej link w narzędziu i kliknij **✓ Zakończ zgłoszenie**.

![Krok 4: na górze przyciski do forum i zaproszenia, niżej duży przycisk następnego kroku, pod nim pole z wpisanym linkiem, zaznaczone jest pole „Also report to the public report repo”](../en/bilder/anfaenger_5.png)

Można też bez Discorda: wyłącz **Używaj Discorda** w **⚙ Ustawienia** → **Komunikaty**. Krok nazywa się wtedy „Wyślij zgłoszenie”, a zgłaszasz tylko w repozytorium.

### Na koniec: repozytorium zgłoszeń

To publiczny zbiór zgłoszeń na GitHub. Pole **Zgłoś też do publicznego repozytorium zgłoszeń** jest już zaznaczone, dlatego po **✓ Zakończ zgłoszenie** otwiera się podgląd.

- Potrzebujesz tylko darmowego konta na GitHub, nikt nie musi cię dopuszczać. **Zaloguj się do GitHub** pokazuje kod, który wpisujesz w przeglądarce. Narzędzie nigdy nie widzi twojego hasła.
- Zgłoszenie zostaje wysłane dopiero po kliknięciu **🌐 Zgłoś publicznie**.
- Bez konta: kliknij **Zakończ bez repozytorium zgłoszeń**, a narzędzie nie zapyta ponownie.
- Obrazy i zapisy dodajesz potem samodzielnie w przeglądarce: **📂 Otwórz folder** pokazuje pliki, a **↗ Otwórz zgłoszenie** otwiera stronę. Przeciągnij je tam do komentarza.
- Jeśli wysyłanie się nie uda, **↗ Formularz w przeglądarce** prowadzi do tego samego celu.

![Okno „Report to the reports repo”, po zalogowaniu: podgląd zgłoszenia, na dole przycisk „🌐 Report publicly”](../en/bilder/anfaenger_6.png)

**＋ Nowe zgłoszenie** zaczyna następne, a **💡 Nowa sugestia** służy do pomysłów. Jeśli zespół o coś dopytuje, na „Start” widać „1 pytanie”. Jedno kliknięcie pokazuje pytanie: napisz odpowiedź, skopiuj ją i wklej w swoim poście.

## 4. Gdzie są moje dane?

Wszystko leży w folderze narzędzia na twoim komputerze, a zgłoszenia w `faelle`. Dlatego nie usuwaj tego folderu. Zapis następuje sam.

Twój komputer opuszcza tylko to, co wkleisz na Discordzie, i to, co wyślesz przyciskiem **🌐 Zgłoś publicznie**. To może przeczytać każdy w internecie i jest widoczne pod twoją nazwą z GitHub. Wcześniej ze ścieżek usuwana jest twoja nazwa użytkownika Windows, a z zapisów nazwy graczy. W logach nazwy innych graczy zostają.
