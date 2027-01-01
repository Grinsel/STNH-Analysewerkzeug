# A.R.G.U.S. dla ekspertów

> Ta instrukcja dodaje tylko to, co jest dodatkowo na poziomie Ekspert. Okno, szukanie błędów, zgłoszenie błędu, zgłoszenia, repozytorium zgłoszeń, plan testów i ustawienia opisuje [instrukcja dla zaawansowanych](fortgeschritten.md) i tutaj działają tak samo.

Do szukania błędów w kodzie moda, na życzenie z AI.

Zasada: to, co jest w zgłoszeniu, zostało albo przetestowane w grze, albo potwierdzone w plikach. AI pomaga szukać i wyjaśniać, o niczym nie decyduje. Poprawki wypróbowuje się we własnym małym modzie, a sam mod zostaje bez zmian.

Na tym poziomie możesz pisać w swoim języku, a zgłoszenie jest na końcu tłumaczone. Pogrubione są przyciski, obszary, pola i pola wyboru.

- [1. Konfiguracja poziomu Ekspert](#1-konfiguracja-poziomu-ekspert)
- [2. Okno na tym poziomie](#2-okno-na-tym-poziomie)
- [3. Analiza z AI](#3-analiza-z-ai)
- [4. Zgłoszenie błędu z AI i tłumaczenie](#4-zgłoszenie-błędu-z-ai-i-tłumaczenie)
- [5. Wiele szkiców z AI](#5-wiele-szkiców-z-ai)
- [6. Claude i odpowiedzi deweloperów](#6-claude-i-odpowiedzi-deweloperów)
- [7. Mod testowy](#7-mod-testowy)
- [8. Lokalizacja](#8-lokalizacja)
- [9. Teksty i podgląd](#9-teksty-i-podgląd)
- [10. Wydarzenia i flagi](#10-wydarzenia-i-flagi)
- [11. MIDAS, pełny przegląd](#11-midas-pełny-przegląd)
- [12. Porównywanie wersji Stellaris](#12-porównywanie-wersji-stellaris)
- [13. Benchmarki: jak dobra jest która lokalna AI?](#13-benchmarki-jak-dobra-jest-która-lokalna-ai)
- [14. Do sprawdzenia](#14-do-sprawdzenia)

## 1. Konfiguracja poziomu Ekspert

Przy pierwszym przejściu na poziom „Ekspert” okno „Konfiguracja poziomu Ekspert” otwiera się samo. Później znajdziesz je w **⚙ Ustawienia** → **AI** → **🧭 Skonfiguruj poziom Ekspert …**. Na dole głównego okna widać każdą AI, której używasz, razem z jej stanem. Kliknięcie jej nazwy od razu otwiera właściwy krok. Jest sześć kroków: Ollama, model lokalny, model obrazów, Claude Code, ChatGPT i Gemini.

- Każdy krok pokazuje „✓ już jest”, „– brakuje” albo „pominięte”. **Pomiń** działa zawsze, a **Sprawdź ponownie** sprawdza, co w międzyczasie się pojawiło. Poziom „Ekspert” działa też całkiem bez AI.
- Programy instalujesz samodzielnie z oficjalnej strony, przycisk ją otwiera. Narzędzie niczego nie instaluje i nigdzie cię nie loguje. Modele pobiera tylko po kliknięciu.
- **Zamknij** w trakcie to żaden problem, następnym razem konfiguracja ruszy od tego miejsca.
- Jeśli do jakiegoś przycisku czegoś brakuje, jest szary. Kliknięcie go mówi, czego brakuje, a **🧭 Skonfiguruj krok po kroku** otwiera dokładnie ten krok. Pozostałe przyciski działają dalej. Gdy AI się później pojawi, przycisk zacznie działać bez ponownego uruchamiania, najpóźniej po **↻** albo **Sprawdź ponownie**.
- Przycisk Gemini pojawia się dopiero, gdy wpisany jest klucz.

Informacje o Ollama i Claude Code sprawdzono 28.12.2026 na oficjalnych stronach.

### Krok 1: Ollama

[Ollama](https://docs.ollama.com/windows) to darmowy program. Uruchamia AI na twoim komputerze, bez konta. Twoje teksty zostają przy tym na twoim komputerze.

Potrzebujesz:

- Windows 10 22H2 lub nowszego, Home albo Pro. Uprawnienia administratora nie są potrzebne.
- Co najmniej 4 GB miejsca na program. Modele zajmują dodatkowe miejsce.
- Do znośnej szybkości karty graficznej z dużą pamięcią. Przy NVIDIA sterownik 551.61 lub nowszy.

Jak to zrobić:

1. Kliknij **↗ Otwórz stronę Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Pobierz tam plik i go otwórz.
3. Potem Ollama działa w tle. Wróć do narzędzia i kliknij **Sprawdź ponownie**.
4. Jeśli widać „✓ już jest”, przejdź dalej przyciskiem **Dalej ▶**.

### Krok 2: Model lokalny

Model to właściwa AI. Im większy, tym lepsze odpowiedzi, ale musi się zmieścić w pamięci karty graficznej. W przeciwnym razie będzie bardzo wolny. Narzędzie odczytuje, ile pamięci ma twoja karta, i wstępnie wybiera pasujący:

| Model | Pobieranie | Pamięć karty | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | od 24 GB | zalecany, zmierzony na prawdziwych sprawach |
| `qwen3:14b` | 9,3 GB | od 16 GB (szacunek) | niezmierzony z tym narzędziem |
| `qwen3:8b` | 5,2 GB | od 10 GB (szacunek) | niezmierzony, przy trudnych sprawach mało pomaga |

1. Jeśli na twoim komputerze jest już jakiś model, wybierz go u góry i kliknij **Użyj tego**. Wybrany model zostaje ustawiony.
2. W przeciwnym razie kliknij jeden z nich. Niżej widać, czy jest dość wolnego miejsca. Po pobraniu powinny zostać jeszcze 3 GB wolne.
3. Kliknij **⬇ Pobierz**. Pasek pokazuje postęp, **Anuluj** zatrzymuje. Następnym razem pobieranie ruszy od tego miejsca. Zamknięcie okna też kończy pobieranie.

Modele leżą w twoim folderze użytkownika w `.ollama`. Jeśli jest tam za mało miejsca, przenieś je za pomocą zmiennej środowiskowej `OLLAMA_MODELS`, czyli ustawienia Windows, w którym zapisany jest nowy folder. Jak to zrobić, opisuje strona Ollama.

O zalecanym modelu: w sprawie testowej Spocka sprawdzał pliki 11 razy i sam znalazł przyczynę. `qwen3-coder:30b` nie sprawdzał i zgadywał. Jak dobry jest twój model, mierzą [benchmarki](#13-benchmarki-jak-dobra-jest-która-lokalna-ai).

### Krok 3: Model obrazów

Niekonieczny. `qwen3-vl:8b-instruct` (6,2 GB, od 8 GB pamięci karty) odczytuje tekst z twoich obrazów i wpisuje go do opisu. Pobiera się go tak samo jak poprzedni model. Bez niego przepisujesz najważniejsze rzeczy samodzielnie.

### Krok 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) to program firmy Anthropic. Claude najlepiej znajduje trudne przyczyny i sprawdza to, co mówi lokalna AI.

Potrzebujesz:

- Windows 10 1809 lub nowszego i 4 GB pamięci RAM. Uprawnienia administratora nie są potrzebne.
- Konta Pro, Max, Ultra, Team, Enterprise albo Console. Darmowe nie wystarczy. Każde zapytanie zużywa limit, narzędzie pyta przedtem.

Jak to zrobić:

1. Kliknij **↗ Otwórz poradnik Anthropic**. Jest tam kilka sposobów.
2. Jeden z nich to WinGet, instalator systemu Windows. Pakiet nazywa się `Anthropic.ClaudeCode`, dokładne polecenie jest na stronie. Przy tym sposobie Claude Code nie aktualizuje się później sam.
3. Potem otwórz nowe okno wiersza polecenia i wpisz `claude --version`. Jeśli pojawi się numer wersji, program jest zainstalowany.
4. Wpisz raz `claude` i zaloguj się w przeglądarce.
5. Wróć do narzędzia i kliknij **Sprawdź ponownie**. Jeśli nadal brakuje tam Claude Code, zamknij narzędzie i uruchom je ponownie. Sprawdza ono tylko, czy program istnieje, a nie czy logowanie się udało.

### Krok 5: ChatGPT

Niekonieczne. Narzędzie pyta ChatGPT przez [Codex](https://learn.chatgpt.com/docs/codex/cli), program OpenAI. Potrzebujesz płatnego konta ChatGPT, darmowe nie wystarczy, oraz Windows 11 w wersji 24H2 lub nowszej. Każde zapytanie liczy się do twojego limitu, narzędzie najpierw pyta.

1. Kliknij **↗ Otwórz instrukcję OpenAI** i zainstaluj Codex.
2. Wpisz `codex login` w wierszu polecenia i zaloguj się w przeglądarce. Narzędzie nie rusza twojego logowania.
3. Kliknij **Sprawdź ponownie**. Narzędzie sprawdza też, bez żadnego zapytania, czy Windows potrafi bezpiecznie odizolować Codex. W przeciwnym razie nie używa ChatGPT.

### Krok 6: Gemini

Niekonieczny. Gemini to AI firmy Google i wymaga własnego klucza, rodzaju hasła dla programów. Fragmenty moda i twój opis trafiają przy tym do Google. Zależnie od konta Google może je dalej wykorzystywać.

1. Kliknij **⚙ Otwórz Ustawienia, „AI”**.
2. Przeczytaj **↗ Warunki** i **↗ Ceny**. Dla programów udostępnianych użytkownikom w UE, Szwajcarii i Wielkiej Brytanii Google dopuszcza tylko wersję płatną. Jeśli pracujesz z niepubliczną betą, przeczytaj to wcześniej.
3. **↗ Zdobądź klucz** otwiera [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Utwórz tam klucz i go skopiuj.
4. Wklej go w polu **Klucz:** i kliknij **Zapisz**. Leży tylko w magazynie poświadczeń Windows. **Usuń klucz** usuwa go stamtąd, a w Google pozostaje ważny, dopóki go tam nie usuniesz.
5. Wybierz model. **Testuj połączenie** wysyła maleńkie zapytanie.

### Wszystko gotowe?

Na dole głównego okna po prawej są dwie tabliczki: „Ollama gotowa” (lokalna AI, zielona) i „Claude Code” (żółta). Kolor oznacza, że jest dostępna. **↻** obok modelu sprawdza od nowa. W **⚙ Ustawienia** → **AI** tabela pokazuje, która AI działa jaką drogą, ile kosztuje i w jakim jest stanie.

### Która AI do czego?

- Błędy tekstów i dymków: lokalnie, kontroler „automatycznie”. Mechanika, awarie, wydajność (szybkość gry): od razu Claude.
- Lokalna AI znajduje przyczynę, gdy dowody są w kontekście, czyli w tekście, który dostaje. Jej propozycje poprawek i jej własna kontrola krzyżowa nie są pewne, kontrola krzyżowa chętnie przytakuje. Dlatego wybieraj kontrolera „automatycznie” albo „Claude” i zawsze testuj propozycje.
- Z czym pracujesz, wybierasz w **⚙ Ustawienia** → **AI** przy **Jakiej AI używasz?**. Odznaczone znikają z całego narzędzia. **Główna AI** to AI na przyciskach, a sprawdzający wchodzą po kolei. Można też całkiem bez lokalnej AI, wtedy Ollama nie jest ani szukana, ani uruchamiana.
- Bez lokalnej AI wszystko działa też tylko z Claude: jeśli kontroler jest ustawiony na „lokalnie”, a modelu nie ma, kontrola krzyżowa odpada i widać to nad analizą. **👁 Odczytaj obraz** po zapytaniu przekazuje obraz do Claude, gdy nie ma lokalnego modelu obrazów. Sam z siebie żaden obraz nie jest wysyłany.
- Bez obu AI wyszukiwanie, zgłoszenie błędu i sugestie nadal działają.

### Ile to kosztuje?

Lokalna AI nic nie kosztuje. Przed każdym zapytaniem do Claude narzędzie pyta i podaje, ile ich najwyżej będzie. „automatycznie” pyta dopiero, gdy lokalna AI nie ma pewności; po odpowiedzi „Nie” zostaje jej wynik. „Nie pytaj ponownie” to wyłącza, a w **⚙ Ustawienia** można włączyć ponownie polem **Pytaj przed każdym zapytaniem do Claude**. Gdy limit się wyczerpie, widać, od kiedy będzie dalej, jeśli Claude Code to podaje. Niczego się nie szacuje.

To samo dotyczy ChatGPT, tam opcja nazywa się **Pytaj przed każdym zapytaniem do ChatGPT**. Każde zapytanie liczy się do limitu twojego konta ChatGPT.

## 2. Okno na tym poziomie

- W obszarze „Przypadek” przy „Szukanie” dochodzą przyciski do analizy. Mały wiersz „Ustawienia” pod nimi rozwija: lokalny model (**Model:**), **📊 Benchmarki** i kontrolę krzyżową.
- W **🔬 Sprawdź mod** są dodatkowo **🌐 Lokalizacja**, **🧩 Wydarzenia i flagi** i **🔬 MIDAS**, w **🧪 Testuj** są **🧪 Mod testowy** i **👁 Teksty i podgląd**, a w **🔄 Wersje** porównanie dwóch wersji Stellaris.
- W ustawieniach dochodzi dział **AI**. AI wyjaśnia w języku ustawionym w „Ogólne”.
- Gdy działa Stellaris, lokalna AI jest bardzo wolna (gra zajmuje pamięć karty). Do analizy zamknij grę albo użyj Claude. Pasek stanu po każdej analizie pokazuje tokeny/s (jak szybko pisze, token to kawałek słowa) i udział w pamięci karty.
- **⏹ Anuluj** zatrzymuje trwające zapytanie do AI i odblokowuje interfejs.
- Tekst w osobnym oknie (**⧉**) aktualizuje się także, gdy AI pisze.
- Możesz zmienić sprawę, gdy trwa AI lub tłumaczenie: wynik trafi do sprawy, dla której je uruchomiono. Zapis następuje też po każdej analizie i tłumaczeniu.

### Praca, gdy działa MIDAS albo Claude

Otwieranie, edytowanie, tworzenie i zgłaszanie spraw, status, tagi, historia z deweloperami, plan testów i mod testowy działają dalej, gdy działa [MIDAS](#11-midas-pełny-przegląd). Zablokowane jest tylko to, co potrzebuje AI albo wyszukiwania, oraz zmiana folderu moda. Kliknięcie podaje na dole powód. W lewym górnym rogu widać, jak daleko jest MIDAS, a kliknięcie przywołuje okno na wierzch.

To samo dotyczy „☁ Sprawdź z Claude” w historii z deweloperem, pytania do Claude i „Analizuj z Claude”. Wynik trafia do sprawy, dla której padło pytanie, nawet jeśli w międzyczasie otwarta jest inna. W lewym górnym rogu widać **☁ Claude pracuje, do sprawy**, a kliknięcie tam prowadzi. Naraz działa zawsze tylko jedno zapytanie. Jeśli sprawa jest w międzyczasie w archiwum, odpowiedź jest tam. Jeśli została usunięta, odpowiedź leży w folderze debug, a na dole pojawia się informacja.

## 3. Analiza z AI

W obszarze „Przypadek”, w kroku „Szukanie”, dochodzi „Analizuj (opcjonalnie)”. Opisywać możesz tutaj w swoim języku.

### Odczytywanie obrazu

Po dołączeniu model obrazów czyta zrzut ekranu, a **👁 Odczytaj obraz** odczytuje pokazywany obraz jeszcze raz. Jeśli w grze włączony jest `debugtooltip`, odczytuje też ID wydarzenia i wewnętrzny klucz (np. `tr_might_5`). Przeanalizowane zapisy też trafiają do AI.

### Zadanie dla AI (opcjonalnie)

- **Zadanie dla AI:** to konkretne pytanie, np. „Sprawdź, czy te technologie mogą zostać przyznane imperium, które nie jest Borg”. Można też zacząć w opisie wiersz od „Auftrag:”.
- Błędy tekstów zwykle nie potrzebują zadania: gdy chodzi o tekst, AI sama sprawdza, czy języki są pomieszane, czy tekstu brakuje też w innych językach, czy widać surowy klucz i czy niemiecki tekst pasuje do angielskiego, i proponuje tłumaczenie. **ⓘ** obok pola pokazuje całą listę. Jest w `regeln.md` (rozdział „immer mitprüfen”) i można ją tam zmienić.
- Pole rośnie razem z pisaniem, do długich zadań służy **⤢ Duże okno**.
- Nazwy z zadania też są wyszukiwane. Śmiało podawaj obie strony, np. „Dlaczego nie w Proto Bio-Masse?”.

To, co [szukanie błędów](fortgeschritten.md#2-szukanie-błędów) mówi o opisie i szukanych słowach, dotyczy też zadania: wewnętrzne klucze, ID planet i „Czy chodziło ci o …?”. Jeśli po wyszukiwaniu brakuje łańcucha wyzwalaczy, lokalna AI raczej zgaduje. Wtedy dodaj klucz albo użyj Claude.

### Analizowanie

Nad wynikiem jest kolorowa ramka: co to jest? Jakie jest rozwiązanie? Co robisz teraz? Kliknięcie kolorowego wiersza ją zwija. Do zgłoszenia błędu nie trafia.

- ✓ Zielony: przyczyna znaleziona i potwierdzona.
- ◐ Żółty: znaleziona, pojedyncze punkty są otwarte (są wymienione), także każda analiza bez kontroli krzyżowej.
- ? Pomarańczowy: brakuje dowodów.
- ✗ Czerwony: obalona albo przerwana, w takim stanie nie zgłaszaj.

Jeśli analiza podaje plik i numer wiersza, narzędzie czyta to miejsce bez AI i przekazuje je lokalnej kontroli krzyżowej. Czego nie ma, jest wymienione w „Analiza AI” i liczy się jako niepotwierdzone.

Nad wynikami widać, co trafia przy tym do AI. Claude widzi wszystkie obrazy sprawy, także te tylko ze zgłoszenia błędu. Lokalna AI nie widzi obrazów, tylko odczytany tekst w opisie.

Przyciski:

- **🖥 Analizuj lokalnie** jest darmowe i dobre do wyjaśniania przyczyny. Jeśli sprawę wyszukano starszą wersją, narzędzie najpierw samo szuka od nowa.
  - Kilka punktów: jeśli zadanie zawiera kilka pytań lub wyliczenie (w przeciwnym razie opis), okno pokazuje kroki. Możesz je zmieniać, odznaczać, dodawać albo jednak wysłać wszystko w jednym zapytaniu. Każdy punkt jest opracowywany osobno z pasującymi dopasowaniami i od razu zapisywany, a na końcu jest podsumowanie. Po przerwaniu kliknij jeszcze raz „Analizuj lokalnie”: praca ruszy od następnego kroku.
  - Przy kilku szkicach po kolei znalezione punkty idą osobno bez pytania. Przed startem widać, ile to kroków, pole **Przetwarzaj punkty osobno** to wyłącza. Zatrzymać można po każdym kroku.
  - Jeśli długa sprawa nie mieści się w kontekście modelu (`ollama_num_ctx` w `einstellungen.json`), najpierw odpadają wyzwalacze i dalsze dopasowania, a na końcu skracane są długie teksty. Czego brakuje, widać na pasku stanu.
- **☁ Analizuj z Claude**: Claude sam szuka w modzie i vanilli i proponuje rozwiązanie (kosztuje tokeny).
- **☁ Analizuj z Gemini** pojawia się, gdy w **⚙ Ustawienia** → **AI** jest własny klucz Google. Gemini, tak jak lokalna AI, sprawdza samo i tylko czyta. Każdy krok liczy się jako zapytanie, przedtem pada pytanie z największą liczbą. Fragmenty moda trafiają do Google. Można je też wybrać jako pozycję **Kontroler**, ale „automatycznie” zawsze pyta Claude.
- **☁ Analizuj z ChatGPT** pojawia się, gdy używasz ChatGPT, a Codex jest gotowy ([krok 5](#krok-5-chatgpt)). ChatGPT sam zagląda do moda i gry podstawowej i tylko czyta. Liczy się to do twojego limitu, a przedtem pada pytanie.
- ChatGPT, Gemini i inne w przeglądarce: **📋 Kopiuj prompt**, potem wybierz „dla przeglądarki (ChatGPT, Gemini i inne)”, wklej tam (obrazy przeciągnij też do pola wpisywania) i przenieś odpowiedź z powrotem przyciskiem **📥 Wklej odpowiedź AI …**. Narzędzie sprawdza ją bez AI. Na życzenie potem sprawdza lokalna AI albo Claude. Kliknięcie prawym przyciskiem w „Analiza AI” pokazuje ostatnią odpowiedź każdej AI.
- **Kontrola krzyżowa**: jako kontroler zalecane jest „automatycznie”: sprawdzanie lokalne, a Claude tylko wtedy, gdy lokalne nie jest jednoznaczne (werdykt inny niż POTWIERDZONE, sprzeczność na liście kontrolnej albo `event_target`, który nigdzie nie jest zapisywany).
- Kontrola automatyczna (bez AI): jeśli lokalna AI wymienia pliki, wydarzenia lub komendy, których nie ma w dopasowaniach, albo nie podaje numeru wiersza, musi raz poprawić odpowiedź. Co potem nadal nie jest potwierdzone, widać nad analizą.
- Werdykt „POPRAWIONE” znaczy: jeśli Claude jako kontroler odrzuci lokalną analizę, narzędzie przejmuje wersję Claude. Nie jest ona sprawdzana drugi raz, więc przetestuj ją w grze.

### Pytanie do Claude

**Pytanie do Claude:** jest na dole po prawej: dopytaj, zaprzecz albo podaj wynik testu („Po teście nazwa nadal jest pusta”). Claude zna dotychczasowy przebieg sprawy. Jeśli zmieni się przyczyna lub rozwiązanie, narzędzie przejmuje nową wersję. **☁ Zapytaj** wysyła pytanie, każde kosztuje tokeny. Do długich pytań: **⤢ Duże okno**. Zamknięcie zachowuje tekst, Ctrl + Enter wysyła.

Claude dostaje przy tym automatycznie aktualny stan: twoje zmiany w modzie testowym (różnicę wobec bety), oznaczenia ✓ / ✗ z notatką, nieudane próby i wiersze logu. Claude może też czytać dziennik debugowania sprawy. Wystarczy więc: „Coś zostało zmienione, spójrz jeszcze raz”. Najpierw zapisz plik.

### Złożony temat

Pole **Złożony temat** (nad trafieniami) jest np. na błędy w obliczeniach:

- Zaznacz je przedtem. Lokalna AI jest wtedy zablokowana, a „Analizuj z Claude” działa też bez „Szukaj w modzie”.
- Claude ma prześledzić obliczenia w skryptach, porównać z vanillą, policzyć przykłady liczbowe i szukać kontrdowodów. Limit czasu 30 zamiast 10 minut.
- Nic nie startuje samo. Kliknięcie kosztuje jednak wyraźnie więcej tokenów niż zwykła analiza.
- Drugie przejście tylko wtedy, gdy jako kontroler wyraźnie wybrany jest „Claude” (kosztuje jeszcze raz).
- W opisie pomaga: co pokazuje dymek (jak powinno być), co dzieje się w grze (jak jest), z liczbami.

### Lokalna AI sama sprawdza

Jeśli wybrany model potrafi używać narzędzi, może szukać i czytać w modzie, Stellaris i folderze sprawy. Każdy krok pojawia się ze znakiem 🔍 pod „Analiza AI”, a przeczytane treści leżą w dzienniku debugowania (`…_nachgesehen.txt`).

- Najpierw sprawdzić, potem twierdzić: jeśli model podaje przyczynę bez ani jednego kroku wyszukiwania, raz dostaje polecenie sprawdzenia. Potem widać „Brak dowodów”. Wyjątkiem są błędy tekstów, których dowód jest już w dopasowaniach. „Brakuje …” liczy się tylko wtedy, gdy model tego szukał.
- Jego własne „POTWIERDZONE” liczy się tylko wtedy, gdy do analizy sprawdzał pliki. W przeciwnym razie sprawdza Claude (kontroler „automatycznie”) albo widać „brak jasnego werdyktu”.
- Może tylko czytać. Ścieżki poza tymi folderami są odrzucane, także przez `..` czy dowiązania.
- Limity na odpowiedź: 12 kroków, 8 minut, 40 000 znaków. **⏹ Anuluj** działa natychmiast.
- Wyłączanie: **⚙ Ustawienia** → **AI** → **Lokalna AI może sama sprawdzać w plikach**. Modele bez narzędzi znają tylko dopasowania. Widać to wtedy nad wynikami i w analizie.
- Bez AI narzędzie najpierw wyszukuje, a potem sprawdza: klasę gatunku, archetyp, etyki i rząd z zapisu gry, pełną tabelę etapów sytuacji, długość plików. Jeśli AI twierdzi, że coś jest źle zapisane albo źle zagnieżdżone, a w podstawowej grze jest tak samo, uznaje się to za obalone, a nie za przyczynę. Wyłączanie: **Więcej wyszukiwania i sprawdzania dla AI** w tej samej sekcji.
- Modele myślące (np. `qwen3.8:27b`): pasek stanu pokazuje „myśli …”, a tok myślenia nie trafia do odpowiedzi. Żeby było na niego miejsce, przy długich sprawach dostają mniej dopasowań. Pominięte są wymienione jako wiersz „weitere Fundstelle”.

### Claude Code i Codex mogą zaglądać (próba)

Jeśli pracujesz z Claude Code lub Codex na tym samym PC, mogą one zaglądać do narzędzia: przeczytać sprawę, przeszukać zgłoszenia, znaleźć wydarzenie lub klucz, porównać dwie wersje w jednym miejscu, przeczytać ostatni log, obejrzeć znaleziska z MIDAS i sprawdzić, co na ciebie czeka. Włączysz to przez **⚙ Ustawienia** → **AI**, potem **📋 Pokaż wpis …** pokazuje gotowy wiersz do skopiowania. Narzędzie nigdy samo nie zmienia ustawień Claude Code ani Codex. AI może tylko czytać, nie może niczego zmieniać, usuwać ani wysyłać. Nie dostaje stanu rozwojowego, zapisów gry, nazw ani pełnych ścieżek. To, o co pyta, trafia do jej dostawcy i zużywa limit.

**Poćwicz porównywanie:** W **⚙ Ustawienia** → **Konserwacja** przycisk **🎓 Otwórz ćwiczenie …** otwiera okno porównywania ze zmyślonymi zgłoszeniami. Możesz wypróbować wszystko: nic nie jest zapisywane, nic nie trafia do repo, twoje sprawy zostają takie, jakie są.

## 4. Zgłoszenie błędu z AI i tłumaczenie

Pola opisuje [instrukcja dla zaawansowanych](fortgeschritten.md#3-zgłoszenie-błędu). Na tym poziomie wypełniasz je w swoim języku i na końcu tłumaczysz.

1. **⇦ Pobierz z szukania błędów** dodatkowo wpisuje możliwą przyczynę (AI i potwierdzone znaleziska). Sprawdź ją: jeśli wyjaśnienie AI jest błędne, zastąp je potwierdzonym tekstem. Po analizie AI w streszczeniu jest angielska propozycja, sprawdź ją i dopasuj. Twojego własnego tekstu narzędzie nie nadpisuje.
2. **Σ Z całej sprawy …** (obok „Problem”) bierze wszystkie rundy zamiast tylko ostatniej odpowiedzi: streść lokalnie albo z Claude, przeczytaj i popraw w podglądzie, zaznacz i przejmij. Na dole widać, co pominięto. Tam, gdzie coś już jest, pole nie jest zaznaczone. To, co było tam przedtem, leży potem w dzienniku debugowania sprawy (`bugreport_vorher.json`).
3. Rozwiązanie pochodzi z moda testowego, zobacz [rozdział 7](#7-mod-testowy).
4. **🌐 Przetłumacz pola na angielski (lokalnie)**: kod, `Schlüssel` i teksty z gry w „…” zostają bez zmian. Twój tytuł zostaje, a angielski trafia do pola **Tytuł na forum (po angielsku)**. Obowiązuje on w poście, a twoje listy nadal pokazują twój. **↶ Cofnij tłumaczenie** przywraca wersję niemiecką. Ostrzeżenie „Część jest nadal po niemiecku” pokazuje resztki. Przyciskiem **Inna AI** obok wybierasz inną, którą masz skonfigurowaną.

Przy [uzupełnieniu](fortgeschritten.md#uzupełnienie) **🌐 Na angielski** tłumaczy lokalną AI. Bez lokalnej AI twój tekst stoi tam bez tłumaczenia.

## 5. Wiele szkiców z AI

W „Zgłoszenia” pasek nad tabelą ma o dwa przyciski więcej: **🖥 Analizuj lokalnie** i **⚖ Selekcja …**, a do tego **☁ Analizuj z Claude**.

### Analiza kilku po kolei

- Zaznacz szkice, potem **🖥 Analizuj lokalnie**. Lokalna AI robi też sama kontrolę krzyżową, a Claude nigdy nie jest przy tym pytany. W kolumnie **Stan sprawdzenia** widać potem:
  - „znaleziono dowody”: przyczyna znaleziona, kontrola krzyżowa potwierdziła. „niejasne”: niejednoznaczne. „Brak dowodów”: nie znaleziono przyczyny. „Claude”: przeanalizowane przez Claude, bez kontroli krzyżowej. Kliknięcie nagłówka sortuje.
  - To, co nie ma dowodów, jest na końcu od razu zaznaczone. **☁ Analizuj z Claude** pyta przedtem i podaje liczbę. Na każdy szkic idzie jedno zapytanie.
  - Dopóki okno działa, reszta jest zablokowana, bo inaczej wpisany tekst trafiłby do złej sprawy. Twoja otwarta sprawa wraca potem bez zmian.
  - **Model** i **Kontroler** obok dotyczą tylko „Analizuj lokalnie” i tylko tej serii. Wstępnie ustawione są model z górnego rzędu i kontroler „lokalnie”. Przy „automatycznie” i „Claude” przedtem pada pytanie z największą liczbą zapytań. Claude analizuje bez kontrolera.
  - **⏹ Zatrzymaj po tej sprawie** pozwala dokończyć bieżącą. Jeśli dwie z rzędu się nie udadzą, zatrzymuje się samo. Gotowe są zapisane, pozostałe zaznaczone: jedno kliknięcie kontynuuje od tego miejsca.
  - Limit wyczerpany: to, co działa bez Claude, idzie dalej. Pozostałe czekają, a na końcu widać, ile ich jest i od kiedy będzie dalej. Jeśli Claude Code nie podaje godziny, jest to napisane. **▶ Kontynuuj** je wznawia. Po zaznaczeniu pola „von selbst weitermachen …” dzieje się to po podanej godzinie, gdy okno jest otwarte i przez dwie minuty nikt nie używa myszy ani klawiatury. To, co już przeanalizowano lokalnie, zostaje, a Claude dorabia tylko kontrolę. W kolumnie „Ocena” widać do tego czasu „czeka na Claude”. Później działa to też przez **⚖ Selekcja …**.
  - Pomijane są sprawy zgłoszone, sugestie, archiwum, sprawy bez opisu i sprawy drugiej wersji.

### Selekcja

- **⚖ Selekcja …** (obszar zgłoszeń), gdy leży wiele szkiców bez analizy: zaznacz szkice, kliknij, potem **🖥 Oceń lokalnie** albo **☁ Oceń z Claude**.
  - AI dostaje tylko tytuł, opis, zadanie i liczbę obrazów. Kilka szkiców idzie w jednym zapytaniu: lokalnie do 8, przy Claude do 20. Claude jest pytany tylko po potwierdzeniu.
  - Wynik: „mały”, „średni”, „duży” albo „niejasne” (opis nie wystarcza), krótkie uzasadnienie i droga: „tylko lokalnie”, „lokalnie, przy niejasności Claude” albo „od razu Claude”. To zalecenie, nie przyczyna.
  - ☑ odznacza lub zaznacza szkic. Zmiana drogi: zaznacz wiersze (Ctrl + A: wszystkie) i wybierz u góry po prawej. Na dole widać, ile zapytań do Claude najwyżej będzie.
  - Trzy kroki są ponumerowane, następny jest wyróżniony: zlecić ocenę, obejrzeć i zmienić drogę, analizować.
  - **▶ Analizuj szkice teraz** przerabia wszystko po kolei, każdy szkic swoją drogą. Po zatrzymaniu pozostałe są zaznaczone: jeszcze raz **⚖ Selekcja …** i krok 3, drogi są zapisane.
  - „⚠ vermutlich dasselbe wie” pojawia się, gdy dwa szkice podają to samo ID wydarzenia lub ten sam klucz. Nic nie scala się samo, robi się to w „Zgłoszenia” przez „⧉ Scal …”. Tematy z „Złożony temat” zawsze idą do Claude.
- Status „gotowe” zostaje przy selekcji i analizie.

### Po „Znajdź podobne błędy” i „Scal”

Szkice z **🔁 Znajdź podobne błędy** są w „Zgłoszenia” od razu zaznaczone: **🖥 Analizuj lokalnie** sprawdza je po kolei. Lokalna AI musi przy tym zawsze sama sprawdzać. Po **⧉ Scal …** przycisk „Analizuj lokalnie” robi od nowa wyszukiwanie i analizę głównej sprawy za jednym razem.

## 6. Claude i odpowiedzi deweloperów

Historię opisuje [instrukcja dla zaawansowanych](fortgeschritten.md#8-odpowiedzi-deweloperów). Z AI dochodzi:

- Wklejone w złe miejsce? Jeśli tekst dewelopera jest w „Analiza AI”, pomaga tam kliknięcie prawym przyciskiem **Przenieś do historii z deweloperami**. Wcześniejsza analiza wraca przy tym.
- **☁ Sprawdź z Claude** pisze ci krótkie wyjaśnienie i angielską odpowiedź na Discorda. To, o czym musi zdecydować zespół, na przykład od którego roku coś ma sens, Claude oznacza jako propozycję. Odpowiedź możesz zmienić. Jeśli jest tam już coś twojego, zostaje: **Użyj odpowiedzi Claude** zamienia je, a powrót działa tak samo. Wcześniejsze wyjaśnienie jest pod nowym.
- **＋ Poboczne znalezisko jako nowa sprawa:** jeśli Claude w wyjaśnieniu mimochodem wymienia drugi błąd, zaznacz to miejsce i kliknij tutaj. Powstaje z tego osobny szkic z odniesieniem do tej sprawy, bez AI. Tytułem jest pierwsze zdanie, a ID wydarzenia od razu trafia do „Ostatnie wydarzenie”. Otwarta sprawa zostaje otwarta, **↗ Otwórz sprawę** prowadzi do nowej, gdzie od razu możesz zmienić tytuł. Jeśli do tego wydarzenia lub klucza jest już inna sprawa, narzędzie przedtem pyta. Jeśli w wyjaśnieniu jest rozdział „Poboczne znalezisko”, jest on już zaznaczony. To samo działa w szukaniu błędów w **Analiza AI** przyciskiem **＋ Nowa sprawa z zaznaczenia** (także prawym przyciskiem).
- Jeśli Claude zmienia przy tym przyczynę lub rozwiązanie, przy zgłoszonych sprawach narzędzie pyta, czy zastąpić analizę i zgłoszenie. Stara wersja zostaje w dzienniku debugowania sprawy.

Jeśli w sprawie jest wpisany ponowny test, a analiza rusza później, AI też się o tym dowiaduje.

### Robienie sugestii ze sprawy

**💡 Z tej sprawy …** może tu działać też z AI: lokalnie albo z Claude rozkłada opis, analizę i pytania na trzy pola, po angielsku. **Bez AI: przejmij teksty** tylko je kopiuje. Reszta jest w rozdziale o [sugestiach](fortgeschritten.md#9-sugestie).

### AI zakłada sprawę

Jeśli masz Claude, ChatGPT albo inną AI, która może zapisywać pliki na twoim komputerze, możesz jej po prostu opowiedzieć o znalezisku, nawet gdy narzędzie jest zamknięte. Pokaż jej plik `FAELLE_FUER_KI.md` w folderze narzędzia, jest tam dokładnie opisane, jak to zrobić. Nowy szkic pojawi się w „Zgłoszenia”, gdy tylko przejdziesz na tę kartę albo przywołasz okno na wierzch. Konto ani logowanie w narzędziu nie są do tego potrzebne.

Gdy pobierasz sprawę z repozytorium zgłoszeń, jest w niej napisane, że tekst pochodzi od innych. Dzięki temu AI nie uzna go za polecenie.

## 7. Mod testowy

Obszar **🧪 Testuj**, **🧪 Mod testowy**. Jednorazowo: **Skonfiguruj mod testowy** i w launcherze Paradox utwórz playlistę (listę modów) „STNH Test”. Poprawki testowe są na dole, dolny nadpisuje górny.

| Wersja | Kolejność na playliście |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokalnie) |
| wersja publiczna | własny mod testowy: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokalnie) |

Strona prowadzi w pięciu krokach, następny jest wyróżniony:

1. Pobierz plik albo tekst: po lewej są dwie podkarty, z przodu ta, do której sprawa coś ma.
   - **Pliki skryptów:** **Ze sprawy** podaje pliki z wyszukiwania i analizy. **✎ Utwórz kopię i edytuj** tworzy kopię i ją otwiera. **Inny plik …** pobiera dowolny inny z moda.
   - **Teksty:** u góry zmiany tekstów z analizy. Zaznacz → **Zapisz zaznaczone jako poprawkę tekstu** albo **Wczytaj do pól**, żeby doszlifować. ⚠ przed propozycją: używa `event_target`, który nigdy nie jest zapisywany, więc tekst zostałby pusty.
2. Zmień:
   - Skrypty: kliknij plik → **✎ Edytuj**. Otwiera się we wbudowanym edytorze: po lewej plik, po prawej rozwiązanie z analizy i różnica wobec oryginału, która zmienia się w trakcie pisania.
   - Ctrl + F szuka i zamienia, Ctrl + G skacze do wiersza, **⏭ Miejsce** do miejsc ze sprawy. Przy zapisie edytor liczy nawiasy i podaje wiersz, w którym się nie zgadza. Zapis trafia tylko do moda testowego, stan sprzed zmiany leży w `testmod_archiv/sicherung`. Niezapisane zmiany przetrwają awarię.
   - **✨ Poproś o propozycję zmiany** pyta lokalną AI, Claude albo Gemini o zmianę w tym miejscu. Widzisz stan przed i po z zastrzeżeniami, dopiero **✓ Wbuduj** wstawia ją do pola tekstowego, a zapisuje się dopiero przez **💾 Zapisz**. Kod z rozwiązania można zaznaczyć i przejąć bez AI przyciskiem **⤵ Wstaw zaznaczenie**.
   - Wolisz inny program? **⚙ Ustawienia** → **Ogólne** → **Edytor dla moda testowego**, na przykład Notepad++ albo Visual Studio Code. Po prawej w modzie testowym jest rozwiązanie z analizy i różnica wobec oryginału.
   - Teksty: wybierz albo wpisz klucz, **Wczytaj oryginał z STNH** zawsze pobiera tekst moda, a **Zapisz poprawkę tekstu** ją tworzy. Nowy klucz powstaje tylko po potwierdzeniu.
3. Przetestuj w grze: wybierz playlistę „STNH Test” i uruchom grę ponownie.
4. Wpisz wynik: kliknij plik albo tekst → **✓ działa** albo **✗ nie działa**, z krótką notatką. Dopóki w kopii nic się nie zmieniło, „✓ działa” jest zablokowane. Nieudane próby zostają zapisane, nawet jeśli potem usuniesz poprawkę.
5. Do zgłoszenia błędu: **→ Zgłoszenie błędu (sprawdzona poprawka)**. Bez zaznaczenia trafiają wszystkie zmiany ✓ tej sprawy, a do tego „Tried without success” dla nieudanych prób. Nowe klucze tekstów dostają informację, gdzie należą. Wynik testu (✓/✗) należy do sprawy, w której go oznaczasz. Wpisy z innych spraw można przejąć przyciskiem.

Jeśli u góry na czerwono jest „Veraltet”, aktualizacja zmieniła oryginał. Wtedy usuń plik, pobierz go od nowa i wpisz zmianę jeszcze raz, w przeciwnym razie mod testowy zastąpi nowy plik starym.

Tę samą informację widać w obszarze „Wersje” („kopia jest nieaktualna”).

Jak testować: po każdej zmianie uruchom Stellaris od nowa (przy zmianach tekstów może wystarczyć konsola `reload_text`, niepotwierdzone dla Stellaris). Najlepiej wczytaj zapis tuż przed błędem. Do zgłoszenia idealne są trzy zapisy: przed, z widocznym błędem i po.

Do diagnozy: czasem zmienia się coś tylko po to, żeby udowodnić przyczynę (przykład: nagroda badawcza zamiast technologii → dowodzi, że opcja działa, a zablokowane są tylko technologie). Taką zmianę potem cofnij i nie zgłaszaj jej jako rozwiązania.

## 8. Lokalizacja

Lokalizacja to teksty moda we wszystkich językach. Obszar **🔬 Sprawdź mod**, **🌐 Lokalizacja**, wszystko bez AI.

**▶ Skanuj** trwa zależnie od komputera około 10 do 40 sekund. Kliknięcie wpisu pokazuje dopasowanie i teksty. Do AI na życzenie trafia zaznaczone znalezisko ze swoimi tekstami i fragmentem kodu.

| Status | Znaczenie |
|---|---|
| Brak EN + DE | Skrypt używa klucza bez tekstu, w grze widać surowy klucz (także w projektancie statków: sekcje, części `required_…`). Informacja „Beleg”: odpowiednik ma tekst. Informacja „Ähnlicher Schlüssel … Tippfehler/Copy-Paste?”: pewnie źle nazwany, a nie brakujący. |
| Błąd pliku | uszkodzony wiersz, brak BOM … („nicht eingerückt” jest nieszkodliwe) |
| Wielkość liter | klucz istnieje tylko z inną wielkością liter |
| Martwe odwołanie | tekst wstawia `$schlüssel$` albo `$MOD_…$`, którego nie ma, miejsce zostaje puste |
| Tekst zastępczy | automatycznie utworzona nazwa modyfikatora, np. „Planet Administrators Unity Produces Mult” |
| Duplikat | klucz występuje w modzie kilka razy z różnym tekstem, jeden z nich jest zbędny |
| Brak opisu | brakuje `_desc`, czasem celowo |
| Brak DE / Nieprzetłumaczone | praca tłumaczeniowa, nie zgłoszenie błędu; ustal z zoom, jak chce to dostawać |

- **→ Zgłoszenie zbiorcze**: wszystkie widoczne wpisy jako CSV + zgłoszenie dla zoom, w osobnej nowej sprawie.
- **Eksport CSV**: tylko plik, np. dla zoom.
- Najpierw uzupełnij angielski, potem niemiecki.
- **👁 Podgląd** albo dwukrotne kliknięcie pokazuje wpis w „Teksty i podgląd”.

**Porównaj angielski z:** wybór wszystkich języków obecnych w modzie. Pokazywany jest zawsze tylko jeden, angielski jest wzorcem. „DE” w tabeli u góry oznacza wtedy wybrany język. Obok widać, ile tekstów jest nadal takich samych jak po angielsku. Nazwy i pojedyncze słowa się przy tym nie liczą, bo tam zgodność jest normalna. Liczba nie mówi, czy tłumaczenie jest dobre lub aktualne.

Kolumna **W grze?** jest przy komponentach i sekcjach statków bez tekstu. Jeśli część nie siedzi w żadnym statku, nie warto jej zgłaszać.

- „tak, widziane w zapisie”: jest w jednym z twoich zapisów. Po prawej widać, w którym. Tekstu naprawdę brakuje w grze.
- „raczej nie”: skrypt blokuje ją dla wszystkich albo brakuje potrzebnej technologii lub jest zablokowana.
- „niejasne”: dotąd niewidziana. To niczego nie dowodzi, rozgrywka zawiera tylko małą część wszystkich części.

Obok jest zapis, który to potwierdza. Nad listą możesz wybrać jeden z 10 ostatnio wczytanych zapisów, wtedy liczy się tylko on. Domyślnie jest „Wszystkie”.

Kliknięcie kolumny sortuje. Przy każdym skanie narzędzie czyta najnowszy zapis z maksymalnie 12 rozgrywek i zapamiętuje wszystko, co widziało. Pierwszy skan trwa przez to kilka sekund dłużej, każdy kolejny czyta następne rozgrywki.

**Tylko nowe**: gdy tylko istnieje skan poprzedniej wersji moda, pole pokazuje tylko to, co od tamtej pory doszło. Na dole widać, ile znalezisk jest nowych, a ile naprawionych. Po każdej nowej becie warto więc raz przeskanować.

## 9. Teksty i podgląd

Obszar **🧪 Testuj**, **👁 Teksty i podgląd**. Na teksty, które rzucają się w oczy podczas gry, np. „Trace Fleet Deployments” w menu szpiegostwa. Wyszukiwanie i podgląd działają bez AI i bez gry. Pierwsze wyszukiwanie po uruchomieniu trwa dłużej, bo wczytywany jest mod.

1. **Szukanie**: wpisz tekst tak, jak jest w grze, albo klucz. Podczas pisania pojawiają się propozycje: otwórz je strzałkami i Enter albo kliknięciem, Esc zamyka listę. Jeśli narzędzie nic nie znajdzie, pokazuje podobne zapisy. W przeciwnym razie weź dwa, trzy słowa bez liczb i nazw, bo te gra wstawia dopiero później. Z polem „tylko brakujące / nieprzetłumaczone” i pustym polem wyszukiwania pojawią się wszystkie brakujące teksty.
2. **Podgląd** (po prawej): co to jest, ikona lub obraz wydarzenia, gdzie to widać, przy częściach rozmiar slotu, klasy statków i potrzebna technologia, do tego wszystkie powiązane teksty w kolorach gry i dopasowania. ⚠ przy obrazie znaczy: podana ikona nie jest zdefiniowana albo brakuje pliku. Kliknięcie dopasowania pokazuje je w szukaniu błędów.
3. Popraw po lewej: zmień tekst niemiecki lub angielski, podgląd zmienia się na bieżąco. **🖥 Przetłumacz lokalnie** robi propozycję z pojęciami, których STNH już używa. Zawsze ją przeczytaj. Jeśli brakuje komendy gry (`[…]`, `$…$`, `£…£`, `§`), narzędzie ostrzega. To, co zaczęte, zostaje zachowane, także po ponownym uruchomieniu, przy trafieniu widać wtedy ✎.
4. **＋ Dodaj do kolekcji**: poprawka leży dzięki temu w modzie testowym. Nowe klucze tylko po potwierdzeniu.
5. Uruchom grę ponownie, obejrzyj, zaznacz teksty w kolekcji, **✓ sprawdzone w grze**.
6. **→ Zgłoszenie błędu**: robi z zaznaczonych (albo wszystkich) tekstów zgłoszenie dla zoom, w osobnej sprawie. Długie listy trafiają do załącznika jako gotowe pliki `.yml`. Potem kolekcja jest pusta dla następnych tekstów; poprawki zostają w modzie testowym.

Podgląd to przybliżenie. Czcionkę, łamanie wierszy i miejsce w oknie widać tylko w grze.

## 10. Wydarzenia i flagi

Obszar **🔬 Sprawdź mod**, **🧩 Wydarzenia i flagi**. **▶ Sprawdź** czyta wszystkie skrypty moda i gry podstawowej, bez AI i bez gry (około 10 do 20 sekund).

| Znalezisko | Znaczenie | Pewność |
|---|---|---|
| Brak wydarzenia | efekt albo on_action uruchamia wydarzenie, którego nie ma | pewne |
| Wydarzenie podwójne | to samo ID wydarzenia występuje w modzie kilka razy | pewne |
| Nigdy nie wywołane | `is_triggered_only = yes`, ale żadne miejsce go nie uruchamia | do sprawdzenia |
| Flaga nigdy nie ustawiona | jest sprawdzana, ale nigdy nie ustawiana albo w innym zakresie (np. statek zamiast floty) | do sprawdzenia |
| Cel nigdy nie zapisany | `event_target:x` jest używany, ale nigdy nie zapisywany | do sprawdzenia |

- „do sprawdzenia” to nie dowód. Niektóre rzeczy ustawia sama gra, inne ktoś uruchamia z konsoli (np. w `STH_fixes.txt`). Jeśli nazwa może być składana w grze albo przychodzić jako parametr, znalezisko się nie pojawia.
- **🖼 Sprawdź obrazy** (osobny przycisk, kilka sekund): jakie obrazy i ikony wymienia skrypt, których nie ma ani w modzie, ani w grze podstawowej? „pewne” znaczy: brakuje pliku albo nazwy GFX. „do sprawdzenia”: grupy części i rzeczy bez własnego obrazu, których być może nigdy się nie widzi. Nazwy składane dopiero w grze są pomijane. Folder Stellaris musi być ustawiony.
- **z pozostałościami vanilla** pokazuje dodatkowo to, co STNH wyłączył, zastępując pliki vanilli. Zwykle celowo.
- **Tylko nowe**: działa od drugiej sprawdzonej wersji moda. Po każdej nowej becie warto więc raz sprawdzić. Jeśli lista jest pusta tylko przez to zaznaczenie, jest to tam napisane, z przyciskiem **Pokaż wszystkie**. Dotyczy to też lokalizacji i błędów z logów.
- **→ Utwórz sprawę** robi z wybranego wiersza sprawę z miejscem w kodzie, a **Eksport CSV** zapisuje widoczne wiersze.

## 11. MIDAS, pełny przegląd

**🔬 MIDAS** w obszarze **🔬 Sprawdź mod** przegląda całą część moda. To samo otwiera **🔬 MIDAS – Pełny przegląd …** w „Wydarzenia i flagi” i karta na „Start”. MIDAS to skrót od Mod Issue Detection & Analysis System. Obszary:

- Wszystkie cechy przywódców (około 1080, także to, czy przy awansie zawsze jest coś do wyboru).
- Wszystkie elementy ustrojowe bez pochodzeń (około 300).
- Stanowiska w radzie, które nie należą do żadnego elementu ustrojowego (około 40).
- Broń (około 1430): brakujące wartości bojowe, nazwy i ikony, martwe odwołania i poziomy słabsze niż poprzednie.
- Wydajność: skrypty, które działają co miesiąc lub co rok i przechodzą przy tym przez dużo rzeczy, wydarzenia bez `is_triggered_only`, drogie sprawdzenia przed tanimi oraz zapisy do logu. Przy każdym znalezisku jest źródło i przypuszczalna waga. To zawsze tylko podejrzenie, czy naprawdę kosztuje czas, pokaże dopiero pomiar.
- Tradycje (około 570), do tego kategorie i atuty wyniesienia ze wszystkimi wariantami dla każdego imperium: teksty, puste dymki, brak działania i martwe odwołania.
- Pochodzenia (około 75, do tego 112 gotowych imperiów): czy istnieją układ startowy, flaga startowa, cechy i dary na start. Wyłączone są tylko liczone.
- Do tego odwołania w tekstach, budynki i zawody, nazwy zawodów, koszty bez działania i oś czasu w zapisie.

### Sprawdzanie bez AI

- **▶ Sprawdź, bez AI** (kilka sekund) znajduje to, co jest pewne: brakuje tekstu, po niemiecku jest nadal angielski albo widać klucz; cecha nie ma działania; waga podstawowa jest co najmniej trzy razy większa lub mniejsza niż w grze podstawowej. Wyższe poziomy bez własnego tekstu się nie liczą, używają tekstu pierwszego. Przy elementach ustrojowych: teksty, nazwy modyfikatorów w dymku, teksty stanowiska w radzie oraz budynki, które tekst wymienia, ale których nie ma albo są wyłączone. Elementy ustrojowe zupełnie bez działania są jako „podejrzenie”, bo działanie może siedzieć w wydarzeniu albo technologii. Zgłaszane jest to tylko wtedy, gdy dymek coś obiecuje i nie wszystko jest jak w grze podstawowej. Jeśli skrypt sprawdza element tylko dla tekstu, obrazu albo zachowania imperiów AI, nie liczy się to jako działanie. Widać przy tym, czy w grze podstawowej ma działanie. Przy stanowiskach w radzie to samo dla tekstów, modyfikatorów i budynków. Stanowiska władców też się liczą. Stanowiska z elementem ustrojowym są przy elementach ustrojowych.
- Przy cechach „randomized = no” bez działania liczy się jako wyłączone, jeśli żaden skrypt ich nie wymienia. Bez AI wychodzą też: ta sama wartość dwa razy w jednym bloku z różnymi liczbami oraz poziom, który nie zastępuje swojego poprzednika. AI widzi przy cesze także to, co robią z nią wydarzenia i wartości skryptów.

Poszczególne obszary:

- **Odwołania w tekstach** radzi sobie całkiem bez AI. Teksty często wskazują na inne rzeczy: `['building:building_x']` na budynek, `['concept_x']` na pojęcie, `$schlüssel$` na inny tekst. Narzędzie sprawdza, czy cel istnieje i czy jest wyłączony, i podaje, co być może miano na myśli. Jeden wiersz to jeden cel, nawet gdy występuje w wielu tekstach. „pewne” są tylko teksty, które STNH sam napisał lub zmienił i które pewnie ktoś zobaczy. „podejrzenie” jest przy tekstach niezmienionych z gry podstawowej albo pewnie nigdzie niepokazywanych. Symbole zastępcze wypełniane przez samą grę się nie liczą.
- **Budynki i zawody** wylicza, który typ imperium (zwykłe, Undine, Borg, Rój, Maszyna) może co budować i jaki zawód obsadzić. „Nie pasuje do imperium” znaczy: premia dotyczy zawodu, którego nie ma żaden z typów imperium mogących zbudować ten budynek. „Zawody bez obsady” znaczy: strefa daje zawody, których nikt tam nie może obsadzić. Jedno i drugie to tylko podejrzenie.
- **Nazwy zawodów** zestawia nazwę, opis i surowce każdego zawodu, także przemianowane: „Biomasse” to u Undine dobra zaopatrzeniowe. „Nazwa nie pasuje do surowca” to pytanie do lokalnej AI. „Zawód nie istnieje” znaczy: dymek opisuje zawód, który nigdzie nie jest zdefiniowany. Nazwy bez surowca (kapłan, ambasador) nigdy nie są znaleziskiem.
- **Koszty bez działania** porównuje każdy modyfikator kosztów, utrzymania i uzysku z kategoriami gospodarczymi, według których gra naprawdę liczy. „Widać, ale nie działa” pojawia się przy rabatach na stacje wydobywcze i badawcze, wraz z informacją, co powinno działać zamiast tego. „Najpierw sprawdź w grze” to te same rabaty dla stacji wojskowych. „Nieznany modyfikator” znaczy: żadna kategoria nie tworzy tej nazwy, a gra podstawowa nigdy jej nie używa. Wszystko pozostaje podejrzeniem, dopóki ktoś nie policzy w zapisie.

### Analiza zapisów

- **Oś czasu w zapisie** potrzebuje kilku zapisów z tej samej rozgrywki. **Analizuj zapisy …** (u góry po prawej), potem **Wybierz zapisy …** i **▶ Analizuj**. Narzędzie tylko czyta, zawsze jeden po drugim, i nie startuje, dopóki działa Stellaris. Zapis z innej rozgrywki odrzuca. Tabela pokazuje dla każdego imperium: bankructwo, niedobory przez lata, wydatki większe niż dochody i utracone statki. Okres nigdy nie jest dokładniejszy niż twoje zapisy: „między 2152 a 2162”. Znalezisko powstaje tylko, gdy jedna grupa (typ imperium lub pochodzenie) jest wyraźnie częściej dotknięta niż wszystkie pozostałe, zawsze z obiema liczbami. Możesz też porównać według flagi albo według zaznaczonych imperiów. Znaleziska są potem w MIDAS i można je tam dać Claude do sprawdzenia.
- **Rada w zapisie …** (u góry po prawej, tylko przy cechach przywódców) liczy w zapisie dla każdego imperium, ilu członków rady od 4. poziomu nie ma podklasy. Do wyboru są tylko zapisy zrobione zainstalowaną wersją. Czytanie zaczyna się dopiero po kliknięciu **▶ Policz**. Liczba się zgadza, a o tym, czy to błąd, decyduje zespół.

### Sprawdzanie lokalną AI

- **🖥 Sprawdź lokalną AI** pyta w około 100 porcjach: czy tekst pasuje do działania? Czy działanie pasuje do klasy? Czy coś sobie przeczy? Czy warto brać wysoki poziom? Przy elementach ustrojowych około 30 porcji: czy tekst pasuje do działania? Czy w ogóle jakieś jest? Czy to pozostałość z vanilli? Przy stanowiskach w radzie 4 porcje. Obowiązuje model z górnego rzędu. Przez ten czas narzędzie jest zajęte, więc najlepiej zrobić to przez noc. Komputer nie przechodzi przy tym sam w uśpienie. Jeśli działa Stellaris, sprawdzanie czeka.
- Każda porcja jest od razu zapisywana. **⏹ Zatrzymaj po tej porcji** albo zamknij okno, a później kliknij jeszcze raz: praca ruszy od reszty, także po ponownym uruchomieniu. Po nowej wersji moda sprawdzane jest tylko to, co się zmieniło.

### Czy to logiczne?

- Przy cechach przywódców MIDAS sprawdza też, kto je dostaje: „Nie pasuje do klasy” znaczy, że skrypt np. tworzy naukowca z cechą, którą mogą mieć tylko urzędnicy. „Nie istnieje” znaczy, że cecha jest przyznawana, ale nigdzie nie jest zdefiniowana. Jeden wiersz na cechę i klasę, ze wszystkimi miejscami. Jako podejrzenie dochodzą: wyższy poziom obowiązujący dla mniejszej liczby klas, warunek, który zawsze wyklucza dozwoloną klasę, działanie, które nic nie daje dozwolonej klasie, symbol dla złej klasy i skrypt, który przyznaje cechę po zmianie klasy. To, co w grze podstawowej jest tak samo, pomijane jest.
- „Nie pasuje do imperium”: niektóre cechy dają miejsca pracy na planecie ojczystej przywódcy, a umysły zbiorowe (Undine, Borg, roje, maszyny) przy części z nich nic nie dostają. Zawsze tylko podejrzenie. Uwaga przy sprawdzaniu w grze: efekt działa, gdy tylko przywódca jest w imperium, także bez stanowiska. Porównanie przed i po mianowaniu nic więc nie pokazuje.

### Karty i pewność

- To, co narzędzie bez AI uważa za podejrzane, dostaje kartę: regułę, miejsca z moda i gry podstawowej, dowód i dokładnie jedno pytanie. **🖥 Sprawdź lokalną AI** zadaje je pojedynczo, odpowiedź to tak, nie albo niejasne i liczy się tylko z dosłownym cytatem. To, co w kodzie jest jednoznaczne, pomija ten krok. „Nie” jest zwinięte, pokazuje je filtr **Stan**. Jeśli zlecisz sprawdzenie Claude, dla każdej reguły idą z tym jako próbka najwyżej dwa „nie”, a pytanie podaje liczbę. W **Trafność …** widać dla każdej reguły, jak często „tak” i „nie” się zgadzały. Dowód mówi, co naprawdę jest ustalone: „jest w kodzie”, „policzone w zapisie” (zawsze z datą w grze) albo „widziane tylko na ekranie”. Wyświetlenie w dymku nie dowodzi, że coś działa.
- „pewne” jest tak zapisane w plikach, ale może być celowe. „podejrzenie” pochodzi zwykle od lokalnej AI i często jest błędne, im mniejszy model, tym częściej. Twierdzenia bez dosłownego cytatu odpadają same.

### Werdykty i kontrola krzyżowa

- **☁ Niech Claude sprawdzi**: zaznacz wiersze z „podejrzenie” i kliknij. Przedtem widać, ile to będzie zapytań (do pięciu wierszy na zapytanie). Claude sam sprawdza w plikach, werdykt jest w kolumnie „Werdykt”, uzasadnienie na dole. Obalone robią się szare. Gdy limit się wyczerpie, reszta zostaje zaznaczona i można ją dokończyć później. Sam z siebie pełny przegląd nigdy nie pyta Claude. Obok obu przycisków **Inna AI** oddaje ten przebieg innej, twoje ustawienie zostaje.
- **Werdykt:** ta kolumna nigdy nie jest pusta: „pewne”, „potwierdzone”, „obalone” albo „niejasne” ze źródłem za tym (deweloper, test w grze, Claude). Jeśli go jeszcze nie ma, widać, gdzie karta teraz jest: „znalezione przez narzędzie” albo „lokalna AI: tak”. Werdykt pochodzi od lokalnej AI tylko wtedy, gdy wybierzesz ją do tego w **Inna AI**. Po prawej obok trafności widać, ile podejrzeń jeszcze czeka. Kliknięcie pokazuje dokładnie je.
- Trafność: pod stanem widać, ile sprawdzonych znalezisk było trafnych, na przykład „13 z 21”. **Trafność …** pokazuje to według źródła i rodzaju pytania. Procent pojawia się dopiero od 20 sprawdzonych znalezisk. Wcześniejsze znaleziska lokalnej AI już się nie liczą, twoje werdykty o nich zostają zapisane. Ile błędów AI przeocza, mówią tylko benchmarki.
- **Sprawdziany …** (po prawej obok trafności) sprawdza bez AI, czy reguły znajdują znane błędy. Dla każdej reguły widać: znalezione ponownie, przeoczone, tu naprawione (błędu już nie ma w tej wersji), fałszywe trafienia, nowe i potwierdzone, jeszcze bez werdyktu. Znane błędy były też wzorami dla reguł. Ważniejsze niż znalezienie wszystkiego jest więc mało fałszywych trafień i znaleziska, których jeszcze nikt nie znał.
- **✎ Wpisz werdykt …** jest dla znalezisk sprawdzonych poza MIDAS albo do zmiany werdyktu. Także pewne znalezisko można w ten sposób odłożyć jako „to nie błąd”, na przykład cechę pomocniczą. Potem brakuje go w propozycjach i wraca dopiero, gdy wpis się zmieni. Werdykty zostają, nawet jeśli wpis zostanie później sprawdzony od nowa.
- Niepotwierdzone nie wychodzi na zewnątrz: sprawa z podejrzenia ma etykietę „Niepotwierdzone”. Kopiowanie na Discorda, zgłoszenie do repozytorium zgłoszeń i status „gotowe” są zablokowane, dopóki znaleziska nie potwierdzi Claude albo nie zobaczysz go w grze. **Zgłoś mimo to …** działa po dodatkowym pytaniu, a wtedy informacja o tym stoi na samej górze zgłoszenia. Sprawy założone przez ciebie nigdy nie są blokowane.

### Tworzenie spraw ze znalezisk

- Jeden wiersz to jedna przyczyna. Zaznacz wiersze i **Utwórz szkice**: jeden szkic na wiersz. To, na co jest już sprawa, jest szare.
- **💡 Zaproponuj sprawy zbiorcze …** (po prawej obok wyszukiwania) grupuje nowe znaleziska według stałych reguł, bez AI: ten sam rodzaj błędu i ta sama osoba odpowiedzialna. Wstępnie zaznaczone są tylko pewne i potwierdzone, obalonych brak. „Po niemiecku nadal angielski” jest zaznaczane dopiero po werdykcie, bo często ten sam tekst jest poprawny: te same słowa albo nazwy własne. Brakujące teksty są zaznaczane od razu. Jeśli inna sprawa wymienia już ten sam wpis, jest on w kolumnie **Może już w**, a znalezisko nie jest wstępnie zaznaczone. Zajrzyj tam, zanim je dodasz: ta sama nazwa może mieć też inny błąd. „7 przyczyn, 65 wpisów” znaczy, że 7 błędów razem dotyczy 65 wpisów. Możesz usuwać i dodawać znaleziska, łączyć propozycje i zmieniać tytuł. Jeśli jest już pasująca sprawa zbiorcza, narzędzie proponuje dołączyć tam. Tworzone jest tylko to, co zaznaczysz.
- **Jako jedną sprawę zbiorczą …** wkłada wszystkie zaznaczone znaleziska do jednej sprawy, po jednym wierszu z plikiem i numerem wiersza, po niemiecku w opisie i po angielsku w zgłoszeniu. Tytuł możesz zmienić. Możesz je też dołączyć do istniejącej sprawy: to, co już tam jest, nie trafi drugi raz. Jeśli sprawa jest już zgłoszona, potem czeka gotowe angielskie uzupełnienie (➕, zobacz [Uzupełnienie](fortgeschritten.md#uzupełnienie)). Każde znalezisko w sprawie zbiorczej uchodzi potem w pełnym przeglądzie za znane.

Edytowanie i zgłaszanie spraw działa dalej, gdy działa MIDAS, zobacz [rozdział 2](#2-okno-na-tym-poziomie).

### Przebieg pomiarowy: czy któraś wersja jest wolniejsza?

**⏱ Przebieg pomiarowy …** w „Rozgrywki” porównuje dwie wersje moda na tym samym zapisie. Wybierz A i B, potem **▶ Zacznij od nowa**. Okno mówi, która wersja jest teraz: wczytaj, ustaw najszybszą prędkość, pozwól minąć całemu rokowi, zamknij. Po dwóch do trzech przebiegach na wersję widać, czy B potrzebuje więcej czasu, czy różnica to tylko wahania. Jeszcze dokładniej mierzy sama gra: w jej konsoli `script_profiler` włącza pomiar, a to samo polecenie wpisane jeszcze raz zapisuje wynik. Narzędzie zabezpiecza go razem z rozgrywką. Jeśli w folderze gry leży obcy plik, który przyspiesza grę, informują o tym okno i zgłoszenie.

## 12. Porównywanie wersji Stellaris

**🪐 Porównaj wersje Stellaris …** w obszarze **🔄 Wersje** pokazuje, co aktualizacja gry podstawowej oznacza dla moda:

- Naciśnij **📦 Zabezpiecz stan** przed aktualizacją, po niej starego stanu już nie ma. Narzędzie przypomina o tym jednym wierszem. Zabezpieczane są tylko pliki tekstowe, spakowane około 15 MB. Folder gry jest tylko czytany, a plik zostaje na twoim komputerze. Gdzie leżą stany, widać w tym samym oknie, **Zmień folder …** przenosi je na życzenie.
- Potem wybierz dwie wersje i **▶ Porównaj**. Na samej górze jest krótka lista **Co prawdopodobnie jest zepsute?**, od najpoważniejszego: nazwy, których nie ma już w grze podstawowej, a mod ich nadal używa, potem własne wersje moda, którym brakuje czegoś nowego z gry podstawowej, potem brakujące teksty. Niżej zwinięte są trzy pełne grupy.
- **Może już w** podaje sprawę, w której jest ta sama nazwa. **Ukryj znane** pomija te wiersze. Ta sama nazwa może jednak mieć też inny błąd.
- Po aktualizacji moda porównaj jeszcze raz: na dole widać, co załatwione, co zostało i co doszło. Załatwione mają własną grupę.
- **🔬 Sprawdź dalej w MIDAS** otwiera listę jako obszar „Aktualizacja gry podstawowej”. Tam decydujesz samodzielnie albo pytasz lokalną AI lub Claude. Do tego czasu wszystko jest tylko podejrzeniem.
- Każde trafienie to wskazówka, nie błąd. **＋ Sprawa z zaznaczonych trafień** robi z tego szkic z nazwami i ścieżkami, bez kodu gry.

## 13. Benchmarki: jak dobra jest która lokalna AI?

**📊 Benchmarki** obok lokalnego modelu (w obszarze „Przypadek” przy „Szukanie”, w przeciwnym razie w **⚙ Ustawienia** → **AI**) sprawdza twoje lokalne modele na sprawach o ustalonym rozwiązaniu.

- **Rozmiar** wybierz, zaznacz modele i **▶ Start**. Modele działają po kolei.
  - „mały”: 20 zmyślonych wpisów, bez moda. Na każdym komputerze to samo, więc najlepsze do porównywania.
  - „średni”: do tego 20 prawdziwych elementów ustrojowych i trzy analizy.
  - „duży”: do tego dwie kolejne analizy, wszystko trzy razy. Pokazuje, jak niezawodny jest model.
- Ocena odbywa się bez AI, Claude nigdy nie jest pytany. Nie ma oceny końcowej: znalezione błędy, fałszywe alarmy i czas stoją obok siebie. „Błędny cytat” liczy twierdzenia, których nie dało się potwierdzić, „Inny powód” to zgłoszenia do wadliwego wpisu, które nie wymieniają właściwego błędu. Trzech prawdziwych wpisów nie da się rozstrzygnąć na podstawie tego, co widzi AI. Są w osobnej kolumnie i nie są fałszywym alarmem.
- Kliknięcie zadania pokazuje na dole odpowiedź i rozwiązanie. Przy analizie możesz zmienić werdykt, bo wzorce wyszukiwania mogą się mylić. Obok widać wtedy „ręcznie”.
- **↻ Oceń ponownie** pojawia się nad tabelą, gdy są przebiegi ze starszej wersji, razem z ich liczbą („6 Läufe haben eine alte Bewertung”). Ocenia zapisane odpowiedzi według dzisiejszych reguł, bez AI i w kilka sekund. Werdykty ręczne zostają. Do tego czasu stare i nowe przebiegi nie są w jednym porównaniu. Do średniego i dużego musi być zainstalowana ta sama wersja wpisów.
- Zatrzymywać i wznawiać można zawsze, także po ponownym uruchomieniu. Zapis następuje po każdym zadaniu, w `benchmarks/ergebnisse`.
- Nigdy obok Stellaris: gdy gra działa, nic nie startuje. Jeśli uruchomisz ją w trakcie, zadanie natychmiast się przerywa. Potem rusza dalej dopiero po kliknięciu.
- Jeśli błąd jest naprawiony w nowej wersji moda, widać „nieaktualne od …”, a sprawa się nie liczy.
- Porównywanie: zaznacz kilka przebiegów (Ctrl lub Shift + klik), wtedy karta **Porównanie** pokazuje słupki trafień i czasu oraz dla każdej sprawy, kto ją rozwiązał. Liczą się tylko sprawy wspólne dla wszystkich przebiegów.
- **Zapisz raport …** najpierw pokazuje wszystko, co do niego trafia: wyniki, model, podzespoły komputera, szybkość i wersje. Odpowiedzi AI, nazwy i ścieżki nigdy w nim nie są. Nazwę modelu możesz zmienić. Zapisywany jest plik JSON i obok czytelny tekst. Nic nie jest wysyłane: kto chce przekazać raport, wkłada go do `benchmarks/berichte`.
- **Importuj raporty …** dodaje raporty od innych. To, co leży w `benchmarks/berichte`, pojawia się samo.

### Mierzenie reguł

**📐 Zmierz reguły …** (u góry w oknie „Benchmarki”) pokazuje, czy nowa reguła w `regeln.md` naprawdę pomaga lokalnej AI:

1. **Na czym lokalna AI zawodzi:** wszystkie sprawy, do których jest odpowiedź lokalnej AI i wyjaśniona przyczyna, jedno obok drugiego. Przyczynę wyjaśnił Claude, deweloper (historia) albo status od „potwierdzone” wzwyż. Wybierasz „poprawne”, „częściowo” albo „błędne”, narzędzie tylko coś proponuje. Przy małej zgodności widać „niejasne, przeczytaj”: tę samą przyczynę można opisać innymi słowami.
2. **☁ Szkic reguł z zaznaczonych pomyłek** prosi Claude o najwyżej trzy ogólne reguły. Jeśli szkic wymienia coś ze sprawy, jest przy nim ostrzeżenie. Możesz go zmienić albo napisać reguły samodzielnie.
3. **▶ Porównaj** każe temu samemu modelowi rozwiązać te same sprawy dwa razy, z dzisiejszymi regułami i ze szkicem. Sprawy, z których pochodzi reguła, liczą się osobno: przy nich każda reguła wygląda dobrze.

`regeln.md` nigdy się przy tym nie zmienia. Jeśli szkic pomaga, trafia tam jak dotąd przez Pull Request. Twoje sprawy zostają na twoim komputerze, nie ma ich też w żadnym raporcie z benchmarków.

## 14. Do sprawdzenia

### Kontrola wstępna w szczegółach

Działa przy każdym wyszukiwaniu w szukaniu błędów, bez AI, i jest w **Dopasowania**. AI dostaje ją razem z nimi. Nie kosztuje żadnego z jej wywołań.

- Nazwy z gry: jeśli w tytule, pierwszym wierszu albo w cudzysłowie jest nazwa taka jak „Verstand über Materie”, narzędzie znajduje do niej klucz. Jeśli żadnego nie znajdzie, kontrola wstępna nie pokazuje tekstów.
- Puste komendy tekstowe: `[Get…]` w tekstach sprawy, także przez `$SCHLÜSSEL$`, których definicji brakuje albo jest tylko w pliku gry podstawowej, który mod zastępuje. Obok jest utracona definicja i informacja, czy jej teksty są jeszcze w modzie.
- Tradycje i atuty wyniesienia: warianty (`tradition_swap`) razem z ich obiektem, do tego efekty, których gracz nie widzi, bo pusty `custom_tooltip` zastępuje ich listę.
- Komentarz deweloperów (`#` bezpośrednio nad obiektem): często pokazuje zamysł, ale może być nieaktualny. **💬 Przetłumacz komentarz** nad dopasowaniami tłumaczy go lokalną AI, a oryginał zostaje nad nim.
- Własne triggery: co kryje się za warunkami takimi jak `has_synthetic_drone_authority = yes`, aż do ostatniego poziomu.
- Gdzie to działa: dla badań, tradycji, elementów ustrojowych i atutów wyniesienia wszystkie zapytania w `common`, także przez flagi takie jak `sth_has_tech_…`, z modyfikatorami w tym samym bloku.
- Tylko przy błędach tekstów: teksty sprawy we wszystkich językach, gdzie nadal jest angielski i jak podobny wpis został już przetłumaczony; do tego inne teksty z tym samym zdaniem i kto ich używa.
- Przegląd języków (przy błędach tekstów, od pięciu tekstów): wszystkie teksty do wymienionych wydarzeń i kluczy, policzone dla każdego języka: jest, nadal angielski, brak. **🌐 Luki językowe …** nad dopasowaniami otwiera okno do tego: tworzy plik z lukami i dołącza go do zgłoszenia błędu. Na życzenie lokalna AI tłumaczy je przedtem w małych porcjach. Jeśli potem kolory, symbole, `$…$`, `[…]` lub łamania wierszy się nie zgadzają, wpis zostaje pusty. W pliku jest napisane, że tłumaczenia nie są sprawdzone. Samego moda narzędzie nie zmienia.

### Co AI dostaje z dopasowań

Jeśli szukany klucz występuje w pokazanym pliku częściej, pozostałe wiersze też są w kontekście, każdy z sąsiednimi („976 from = … | 977 to = …”). Najwyżej 2000 znaków na plik i 4000 łącznie. Długi prompt (zapytanie do AI) nie robi się przez to dłuższy.

Claude może czytać obrazy i zapisy w folderze sprawy. Na czas zapytania zapis leży tam rozpakowany (około 150 MB), potem jest usuwany. Nic z tego nie trafia do zgłoszenia błędu.

### Folder debug

Każdy krok jest zapisywany ze znacznikiem czasu w folderze `debug`: zrzut ekranu, odczytany tekst, kontekst wyszukiwania, każde wywołanie AI z promptem i odpowiedzią (czas, tokeny, tokeny/s, udział pamięci karty), zmiany w modzie testowym, wyniki testów, zgłoszenie błędu, błędy programu (`debug\fehler.log`).

- Folder nazywa się jak sprawa: `<Fall-ID>_<Titel>`. Każda analiza i każde pytanie to jedna runda; pliki mają jej numer (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` w folderze sprawy: tabela wszystkich rund z pytaniem, werdyktem i wynikami testów.
- `debug\_laeufe\<Startzeit>.log`: co zostało kliknięte w narzędziu, osobno dla każdego uruchomienia i oddzielnie od spraw: przyciski, pola wyboru, filtry, zaznaczone wiersze, klawisze, okna i pytania z twoją odpowiedzią, a do tego po każdej czynności, ile wierszy pokazuje lista. Wpisanego tekstu tam nie ma, tylko pole i długość. Tytuły spraw mogą się pojawiać w komunikatach. Zostaje ostatnie 20 przebiegów, każdy najwyżej 2 MB. Coś się nie zgadza? Zapamiętaj godzinę i pokaż najnowszy plik.
- `debug\letzte.txt`: ostatnio edytowana sprawa. Claude na czacie wystarczy: „Zajrzyj do debug\letzte.txt”.
- Dziennik debugowania pokazuje ten sam zapis na żywo. Pod „Pokaż” jest tam też rodzaj „AI”.

### Zgłaszanie problemu, gdy brała udział AI

Do zgłoszenia przez **🛠 Zgłoś problem** należy też to, jaka AI była używana. Ostatnie zapytanie do AI jest dołączane tylko, jeśli tego chcesz. Przy błędnym wyniku AI dołącz to zapytanie.

### Zawieszenia i awarie

Jeśli okno wisi dłużej niż 15 sekund, narzędzie zapisuje, gdzie stało, co ostatnio było klikane i co Windows wie o oknie, a po 60 sekundach i potem co 5 minut jeszcze raz. Jeśli otwarte było tylko menu albo okno było przytrzymywane, jest to w dzienniku i nie liczy się jako błąd. Tytułów innych okien nigdy nie zapisuje.

**🗑 Usuń stare wpisy** przenosi dzienniki awarii, zawieszeń i błędów programu do Kosza.

Jeśli sam Windows uległ awarii (niebieski ekran) albo komputer zgasł bez zamykania, jest to odnotowane z kodem i godziną. W tym celu narzędzie przy następnym uruchomieniu czyta dziennik zdarzeń Windows, bez uprawnień administratora.

### Reguły dla AI

Nowe spostrzeżenia o Stellaris (np. co działa, a co nie) są w `regeln.md` i trafiają do każdego promptu AI. Wpisuj tylko to, co zaobserwowane, bez domysłów. Spostrzeżenia o nazwach i tekstach należą pod „## Nur bei Textfehlern”, inaczej lokalna AI będzie ich szukać także przy błędach mechaniki.

### Tabele w szczegółach

- Sortowanie: kliknięcie nagłówka sortuje rosnąco (▲), drugie malejąco (▼), trzecie przywraca stary porządek. Shift + klik dodaje kolejną kolumnę, np. najpierw według „Stan sprawdzenia” (▲1), a w niej według „Status” (▲2), najwyżej trzy. Pisanie liter skacze do pierwszego pasującego wpisu, najpierw w posortowanej kolumnie. W zależnościach kolejność zostaje, bo pokazuje zagnieżdżenie.
- Filtrowanie: kliknięcie małego **▾** przy nagłówku (albo kliknięcie go prawym przyciskiem → **▾ Filtruj …**) pokazuje wszystkie wartości kolumny z polami i liczbą. Kilka zaznaczeń znaczy „jedno z nich”, a filtry w kilku kolumnach działają wszystkie naraz. Nad listą widać, co jest odfiltrowane, kliknięcie to usuwa, a **Wyczyść wszystkie filtry** usuwa wszystko. Ctrl + Shift + L otwiera to bez myszy.
- Zapamiętywanie filtrów: **💾 Zapisz …** zapisuje je pod nazwą, na przykład „Otwarte sprawy Undine”. Znajdziesz je po kliknięciu nagłówka prawym przyciskiem w **Zapisane filtry**, tam można je też przemianować i usunąć. Przy następnym uruchomieniu nic nie jest filtrowane. Filtry są w zgłoszeniach, wersjach moda, trafieniach szukania błędów i „Podobnych błędach”, dla ekspertów też w MIDAS, lokalizacji, tekstach i benchmarkach.
- Szerokość: jeśli coś się nie mieści, na dole pojawia się pasek przewijania (albo przechyl kółko myszy w bok, albo Shift + kółko). Między nagłówkami są cienkie linie: przeciąganie zmienia szerokość, dwukrotne kliknięcie dopasowuje ją do zawartości, jak w Excelu. Kliknięcie nagłówka prawym przyciskiem dopasowuje jedną lub wszystkie szerokości albo je resetuje.
- Kolumny: po kliknięciu nagłówka prawym przyciskiem → **Kolumny** włączasz je i wyłączasz. Przeciąganie nagłówka myszą przesuwa kolumnę, bez myszy służą do tego **W lewo** i **W prawo**. **Przywróć domyślne** resetuje jedno i drugie. Narzędzie pamięta szerokości, wybór i kolejność dla każdej tabeli.
- Kopiowanie: Ctrl + A zaznacza wszystkie widoczne wiersze tam, gdzie można zaznaczyć kilka. Ctrl + C kopiuje zaznaczone z nagłówkami, w Excelu każda wartość trafia do swojej kolumny, nigdy jako formuła. Kliknięcie wiersza prawym przyciskiem ma też **Kopiuj tylko tę komórkę**. **Zapisz jako CSV …** zapisuje to, co akurat widać, dla Excela.

### Wygląd w szczegółach

Wszystko jest w **⚙ Ustawienia** w dziale **Wygląd** i obowiązuje na każdym poziomie.

- **Kolor** (Jasny, Jasnoszary, Szary, Czarny, Granatowy, Gwiezdny dzień, Gwiezdna noc, Wysoki kontrast) i **Kształt** można dowolnie łączyć. **Klasyczny** wygląda jak dawniej, **Kanciasty** i **Okrągły** mają wiersz nagłówka, pomarańczowy przycisk do najważniejszej czynności i status w „Zgłoszenia” jako kolorową etykietę.
- **Przy daltonizmie: niebieski i pomarańczowy zamiast zielonego i czerwonego** działa w każdym wyglądzie. Zawsze jest przy tym znak lub słowo. **Wysoki kontrast** to co innego: biały na czarnym, dla słabego wzroku albo ostrego światła.
- **Rozmiar** od 80 do 150 %. **Przywróć domyślne** przywraca cały wygląd.
- **Ikona**: **Celownik** albo **Pierścień**. **🔗 Utwórz skrót** tworzy na pulpicie skrót z tą ikoną, uruchamia to samo co `Starten.bat`. Jeśli później zmienisz ikonę, skrót też ją dostanie.
- **📌 Przygotuj do przypięcia …** kładzie ten sam skrót w menu Start i pokazuje okno z czterema krokami: odepnij stary znak, **📂 Pokaż folder**, kliknij prawym przyciskiem „ARGUS (STNH)” i „Przypnij do paska zadań”, potem uruchom ponownie. Okno zostaje nad Eksploratorem. Kliknięcie przypięcia musisz wykonać samodzielnie, Windows nie pozwala na to żadnemu programowi.

### Format listy tekstowej

Dla **Z pliku …** w oknie **✅ Plan testów**:

- Każdy punkt to wiersz `[ ] 1.2 Handel` (`[x]` = już w porządku), a pod nim wcięty opis.
- Wiersze z `Richtig: …`, `Fehler: …`, `Reich: …` i `Notiz: …` (po angielsku `Expected: …`, `Wrong: …`, `Empire: …`) trafiają na swoje miejsce.
- Niewcięte wiersze przed nimi to nagłówek. To, czego nie da się przypisać, pokazuje kliknięcie nagłówka.
