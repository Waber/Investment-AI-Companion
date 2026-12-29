"""Polish and English message catalogs for the /ui pages.

Simple dicts, not gettext. The UI has two languages and a few dozen
strings, so a catalog a reader can open in one file is enough. Add a
string by putting the same key in both dicts. ``translate`` falls back
to Polish when the selected language has no entry. A test checks that
the two catalogs have the same keys, so a missing translation fails
before a page renders the key name.

Data values (names, tickers, source ids) are not in these catalogs.
"""

LANGUAGE_COOKIE = "ui_lang"
SUPPORTED_LANGUAGES = ("pl", "en")
DEFAULT_LANGUAGE = "pl"

_POLISH = {
    "app_name": "Investment AI Companion",
    "language.label": "Język",
    "language.pl": "PL",
    "language.en": "EN",
    "nav.instruments": "Instrumenty",
    "nav.watchlist": "Watchlista",
    "nav.import": "Import Yahoo",
    "nav.primary": "Główna nawigacja",
    "search.label": "Szukaj instrumentu",
    "search.placeholder": "Ticker, ISIN lub nazwa",
    "page.watchlist_title": "Watchlista",
    "watchlist.empty": (
        "Watchlista jest pusta. Dodaj spółkę serduszkiem na jej stronie."
    ),
    "watchlist.go_to_instruments": "Przejdź do listy instrumentów",
    "column.company": "Spółka",
    "column.price": "Cena",
    "column.change": "Zmiana",
    "column.trend": "Trend 3 mies.",
    "column.latest_bar": "Notowanie z",
    "watchlist.change_since": "wobec {date}",
    "watchlist.stale": "nieaktualne",
    "watchlist.stale_hint": "Notowanie starsze niż {days} dni",
    "watchlist.no_prices": "brak notowań",
    "watchlist.source": "źródło: {source}",
    "watchlist.add": "Dodaj do watchlisty",
    "watchlist.remove": "Usuń z watchlisty",
    "watchlist.remove_named": "Usuń {name} z watchlisty",
    "research.toggle": "Notatki i tezy",
    "research.toggle_count": "Notatki i tezy ({count})",
    "research.theses": "Tezy",
    "research.notes": "Notatki",
    "research.no_theses": "Brak tez.",
    "research.no_active_theses": "Brak aktywnych tez.",
    "research.no_notes": "Brak notatek.",
    "research.edited": "edytowano {datetime}",
    "research.since": "od {date}",
    "research.closed_on": "zamknięta {date}",
    "research.status_active": "aktywna",
    "research.status_closed": "zamknięta",
    "research.closed_theses": "Zamknięte tezy ({count})",
    "research.new_note": "Nowa notatka",
    "research.edit_note_named": "Edytuj notatkę z {datetime}",
    "research.delete_note_named": "Usuń notatkę z {datetime}",
    "research.edit_thesis_named": "Edytuj tezę „{title}”",
    "research.delete_thesis_named": "Usuń tezę „{title}”",
    "research.close_thesis_named": "Zamknij tezę „{title}”",
    "research.reopen_thesis_named": "Otwórz ponownie tezę „{title}”",
    "field.thesis_title": "Tytuł",
    "field.thesis_body": "Dlaczego kupiłem",
    "field.thesis_breakers": "Kiedy sprzedam / co złamie tezę",
    "field.note_body": "Treść notatki",
    "page.list_title": "Instrumenty",
    "page.detail_title": "Szczegóły instrumentu",
    "detail.facts": "Dane instrumentu",
    "filter.search": "Szukaj",
    "filter.type": "Typ",
    "filter.exchange": "Giełda",
    "filter.currency": "Waluta",
    "filter.any": "wszystkie",
    "filter.apply": "Filtruj",
    "filter.clear": "Wyczyść filtry",
    "nav.skip": "Przejdź do treści",
    "column.ticker": "Ticker",
    "column.name": "Nazwa",
    "column.type": "Typ",
    "column.exchange": "Giełda",
    "column.currency": "Waluta",
    "column.source": "Źródło",
    "column.as_of": "Stan na",
    "column.metric": "Wskaźnik",
    "badge.synthetic": "dane syntetyczne",
    "missing": "brak danych",
    "list.empty": "Brak instrumentów",
    "list.results": "Wyniki: {count}",
    "field.ticker": "Ticker",
    "field.isin": "ISIN",
    "field.name": "Nazwa",
    "field.type": "Typ",
    "field.exchange": "Giełda",
    "field.currency": "Waluta",
    "field.country": "Kraj",
    "field.sector": "Sektor",
    "field.industry": "Branża",
    "field.website": "Strona",
    "field.description": "Opis",
    "field.source": "Źródło",
    "field.as_of": "Stan na",
    "type.stock": "akcja",
    "type.etf": "ETF",
    "type.etc": "ETC",
    "metrics.annual": "Dane roczne",
    "metrics.quarterly": "Dane kwartalne",
    "metrics.other": "Inne okresy",
    "metrics.none": "Brak raportów",
    "fund.title": "Atrybuty funduszu",
    "fund.issuer": "Emitent",
    "fund.underlying": "Indeks lub instrument bazowy",
    "fund.ter": "TER",
    "fund.domicile": "Siedziba",
    "fund.replication": "Metoda replikacji",
    "fund.distribution": "Polityka dystrybucji",
    "fund.aum": "Aktywa w zarządzaniu",
    "fund.aum_as_of": "Aktywa na dzień",
    "price.title": "Miary z cen",
    "price.return_1y": "Stopa zwrotu 1 rok",
    "price.return_3y": "Stopa zwrotu 3 lata",
    "price.volatility": "Zmienność roczna",
    "price.drawdown": "Maksymalne obsunięcie",
    "price.range": "Zakres",
    "price.no_prices": "brak notowań",
    "price.insufficient": "za krótka historia",
    "score.title": "Ocena instrumentu",
    "score.scope": (
        "Ta ocena dotyczy typu „{type}”. Każdy typ ma własne składniki "
        "i wagi, więc nie porównuj jej z oceną instrumentu innego typu."
    ),
    "score.unavailable": (
        "Nie udało się odczytać zestawu wag, więc ocena jest niedostępna."
    ),
    "score.total": "Wynik (0–100)",
    "score.no_score": "brak oceny",
    "score.no_score_hint": (
        "Żaden składnik z wagą większą od 0 nie ma użytecznych danych. "
        "To nie jest wynik 0."
    ),
    "score.coverage": "Pokrycie",
    "score.coverage_value": "{available} z {total} składników",
    "score.weight_set": "Zestaw wag",
    "score.weight_set_value": "wersja {version}",
    "score.weight_set_default": "wersja {version}, domyślne równe wagi",
    "score.scored_on": "Obliczono na dzień",
    "score.oldest": "Najstarsza użyta dana",
    "score.how": (
        "Każdy składnik ma ocenę od 0 do 100, średnią z ocen jego miar. "
        "Udział to waga składnika podzielona przez sumę wag składników, "
        "które weszły do wyniku. Wkład to udział razy ocena składnika. "
        "Wynik to suma wkładów. Wkłady są zaokrąglone do setnych tak, "
        "by ich suma była równa wynikowi. Składnik bez danych jest "
        "pominięty, a udziały pozostałych rosną."
    ),
    "score.components": "Składniki oceny",
    "score.col.component": "Składnik lub miara",
    "score.col.value": "Wartość",
    "score.col.normalized": "Ocena 0–100",
    "score.col.weight": "Waga",
    "score.col.share": "Udział",
    "score.col.contribution": "Wkład",
    "score.component.profitability": "Rentowność",
    "score.component.valuation": "Wycena",
    "score.component.balance_sheet": "Bilans",
    "score.component.growth": "Wzrost",
    "score.component.cost": "Koszt",
    "score.component.size": "Wielkość",
    "score.component.volatility": "Zmienność",
    "score.component.max_drawdown": "Maksymalne obsunięcie",
    "score.left_out": "pominięty w wyniku",
    "score.unused": "waga 0, nie wchodzi do wyniku",
    "score.reason.stale": "dane nieaktualne",
    "score.reason.not_scored": "wartość, której ta skala nie ocenia",
    "score.reason.unsupported_currency": "waluta inna niż {currencies}",
    "score.reason.window_too_long": (
        "okno cen ma {days} dni, więcej niż {limit}"
    ),
    "score.source_manual": "wpis ręczny",
    "score.source_mixed": "różne, zobacz miary",
    "score.assumptions": "Założenia i ograniczenia",
    "score.freshness_stock": (
        "Wskaźnik ze sprawozdania liczy się, gdy koniec okresu jest "
        "nie starszy niż {days} dni przed dniem obliczenia."
    ),
    "score.freshness_fund": (
        "TER i aktywa liczą się do {fund_days} dni, a zmienność "
        "i obsunięcie do {price_days} dni przed dniem obliczenia. "
        "Okno cen może mieć najwyżej {window_days} dni."
    ),
    "score.size_fx": (
        "Wielkość jest oceniana tylko dla aktywów w {currencies}, bez "
        "kursu walut: 1 {base} liczy się jak 1 {quote}."
    ),
    "score.partial": (
        "Przy niepełnym pokryciu wynik opiera się na mniejszej liczbie "
        "składników i mówi mniej o instrumencie."
    ),
    "score.limits": (
        "Ocena korzysta tylko z danych zapisanych w aplikacji. "
        "Nie uwzględnia wiadomości, prognoz ani zdarzeń po dacie danych."
    ),
    "score.scales": (
        "Skale miar (jaka wartość daje 0, a jaka 100) są opisane "
        "w docs/scoring.md."
    ),
    "not_found.title": "Nie znaleziono instrumentu",
    "not_found.body": (
        "Ten identyfikator nie wskazuje zapisanego instrumentu."
    ),
    "research_not_found.title": "Nie znaleziono notatki ani tezy",
    "research_not_found.back": "Wróć do notatek i tez",
    "metric.revenue": "Przychody",
    "metric.net_income": "Zysk netto",
    "metric.total_assets": "Aktywa razem",
    "metric.total_liabilities": "Zobowiązania razem",
    "metric.total_equity": "Kapitał własny",
    "metric.roe": "ROE",
    "metric.roa": "ROA",
    "metric.gross_margin": "Marża brutto",
    "metric.net_margin": "Marża netto",
    "metric.current_ratio": "Wskaźnik bieżący",
    "metric.quick_ratio": "Wskaźnik szybki",
    "metric.debt_to_equity": "Dług do kapitału",
    "metric.debt_to_assets": "Dług do aktywów",
    "metric.asset_turnover": "Rotacja aktywów",
    "metric.inventory_turnover": "Rotacja zapasów",
    "metric.revenue_growth": "Wzrost przychodów",
    "metric.net_income_growth": "Wzrost zysku netto",
    "metric.pe_ratio": "Cena/zysk (P/E)",
    "metric.pb_ratio": "Cena/wartość księgowa (P/B)",
    "metric.ev_ebitda": "EV/EBITDA",
    "action.create_company": "Dodaj instrument",
    "action.edit_company": "Edytuj instrument",
    "action.delete_company": "Usuń instrument",
    "action.add_metrics": "Dodaj wskaźniki",
    "action.edit_metrics": "Edytuj wskaźniki",
    "action.add_fund": "Dodaj atrybuty",
    "action.edit_fund": "Edytuj atrybuty",
    "action.delete_fund": "Usuń atrybuty",
    "action.delete_metrics": "Usuń wskaźniki",
    "action.save": "Zapisz",
    "action.confirm_delete": "Usuń",
    "action.cancel": "Anuluj",
    "action.add_note": "Dodaj notatkę",
    "action.edit": "Edytuj",
    "action.delete": "Usuń",
    "action.new_thesis": "+ Nowa teza",
    "action.close_thesis": "Zamknij tezę",
    "action.reopen_thesis": "Otwórz ponownie",
    "page.create_company": "Nowy instrument",
    "page.edit_company": "Edycja instrumentu",
    "page.delete_company": "Usuwanie instrumentu",
    "page.create_metrics": "Nowe wskaźniki",
    "page.edit_metrics": "Edycja wskaźników",
    "page.create_fund": "Nowe atrybuty funduszu",
    "page.edit_fund": "Edycja atrybutów funduszu",
    "page.delete_fund": "Usuwanie atrybutów funduszu",
    "page.delete_metrics": "Usuwanie wskaźników",
    "form.error_summary": "Popraw zaznaczone pola.",
    "field.period_end": "Koniec okresu",
    "field.period_type": "Typ okresu",
    "field.updated_at": "Ostatnia zmiana",
    "delete.company_warning": (
        "Usunięcie tej spółki usuwa także jej wskaźniki finansowe, "
        "notatki i tezy."
    ),
    "delete.company_question": "Usunąć tę spółkę?",
    "delete.metrics_warning": ("Usunięcie tych wskaźników nie usuwa spółki."),
    "delete.metrics_question": "Usunąć te wskaźniki?",
    "delete.fund_warning": (
        "Usunięcie atrybutów nie usuwa instrumentu, "
        "jego notowań, notatek ani tez."
    ),
    "delete.fund_question": "Usunąć te atrybuty?",
    "delete.note_question": "Usunąć tę notatkę?",
    "delete.thesis_question": "Usunąć tę tezę?",
    "hint.period_end": (
        "Czas bez strefy jest zapisywany jako UTC. "
        "Przykład: 2024-12-31T00:00:00."
    ),
    "hint.period_type": (
        "Do 20 znaków. Strona szczegółów grupuje annual i quarterly. "
        "Inna wartość trafia do innych okresów."
    ),
    "hint.period_type_locked": (
        "Typ okresu zostaje taki, jak przy utworzeniu wskaźników."
    ),
    "hint.numbers": (
        "Puste pole oznacza brak danych. "
        "NaN i nieskończoność nie są liczbami."
    ),
    "hint.ter": ("Podaj TER w procentach od 0 do 100. 0.07 oznacza 0.07%."),
    "hint.date": ("Data w postaci RRRR-MM-DD, na przykład 2026-09-30."),
    "error.required": "To pole jest wymagane.",
    "error.too_long": "Za długa wartość.",
    "error.max_200": "Najwyżej 200 znaków.",
    "error.max_5000": "Najwyżej 5000 znaków.",
    # A no-break space (U+00A0) between 10 and 000: the thousands
    # separator of Polish numbers in this app, so it never wraps.
    "error.max_10000": "Najwyżej 10\u00a0000 znaków.",
    "error.too_short": "Za krótka wartość.",
    "error.ticker": (
        "Ticker musi mieć od 1 do 20 znaków ASCII: "
        "litery, cyfry albo . _ - ^ =."
    ),
    "error.currency": "Waluta musi mieć dokładnie trzy litery.",
    "error.website": (
        "Podaj adres http:// lub https:// albo zostaw pole puste."
    ),
    "error.number": "Podaj skończoną liczbę albo zostaw pole puste.",
    "error.amount_range": (
        "Podaj kwotę od -1e18 do 1e18 albo zostaw pole puste."
    ),
    "error.ter_percent": "TER musi być procentem od 0 do 100.",
    "error.date": "Podaj datę, na przykład 2026-09-30.",
    "error.aum_needs": "Podaj walutę i datę aktywów razem z kwotą.",
    "error.aum_extra": "Waluta i data aktywów wymagają kwoty.",
    "error.fund_exists": "Atrybuty tego instrumentu są już zapisane.",
    "error.fund_delete": "Nie udało się usunąć atrybutów.",
    "error.datetime": ("Podaj datę i czas, na przykład 2024-12-31T00:00:00."),
    "error.invalid": "Ta wartość jest nieprawidłowa.",
    "error.control_char": "To pole nie może zawierać znaków sterujących.",
    "error.bidi": (
        "To pole nie może zawierać ukrytych znaków " "ani znaków kierunkowych."
    ),
    "error.surrogate": "To pole nie może zawierać niesparowanych surogatów.",
    "error.instrument_type": "Typ musi być STOCK, ETF albo ETC.",
    "error.duplicate_company": (
        "Istnieje już spółka o tej nazwie lub tym tickerze."
    ),
    "error.duplicate_ticker": "Istnieje już spółka o tym tickerze.",
    "error.duplicate_isin": "Istnieje już spółka o tym numerze ISIN.",
    "error.duplicate_metrics": (
        "Wskaźniki dla tej spółki, końca okresu i typu okresu już istnieją."
    ),
    "error.constraint": (
        "Nie można zapisać tych danych, bo naruszają regułę unikalności."
    ),
    "error.storage": "Nie udało się zapisać. Spróbuj ponownie.",
    "error.method_title": "Metoda niedozwolona",
    "error.method_body": "Ta strona nie obsługuje tej metody.",
    "error.forbidden_title": "Żądanie zostało odrzucone",
    "error.forbidden_body": (
        "Zmiana danych jest możliwa tylko z tej samej strony."
    ),
    "yahoo.import_link": "Pobierz z Yahoo",
    "yahoo.import_title": "Pobierz instrument z Yahoo",
    "yahoo.import_submit": "Pobierz",
    "yahoo.refresh": "Odśwież dane z Yahoo",
    "yahoo.refresh_prices": "Odśwież notowania",
    "yahoo.terms": (
        "Dane Yahoo Finance, pobierane przez yfinance, są przeznaczone "
        "wyłącznie do użytku osobistego. Ta aplikacja ich nie "
        "rozpowszechnia ani nie publikuje."
    ),
    "yahoo.hint_type": (
        "ETC może zostać zapisany jako akcja, bo Yahoo oznacza go jako "
        "EQUITY. Typ można potem zmienić na formularzu edycji."
    ),
    "yahoo.hint_aum": (
        "Aktywa w zarządzaniu wpisuje się ręcznie, gdy Yahoo nie podaje "
        "datowanej wartości. Brakująca liczba zostaje pusta, a nie zerem."
    ),
    "yahoo.imported": "Instrument został zapisany.",
    "yahoo.refreshed": "Dane instrumentu zostały odświeżone.",
    "yahoo.no_data": "Dostawca nie ma danych dla tego tickera.",
    "yahoo.no_prices": "Dostawca nie ma notowań dla tego instrumentu.",
    "yahoo.no_metrics": (
        "Dostawca nie ma wskaźników TTM dla tej spółki. "
        "Brakujące wartości nie zostały zapisane jako zero."
    ),
    "yahoo.metrics_kept": (
        "Ręczny, demonstracyjny lub przykładowy wiersz wskaźników "
        "pozostał bez zmian."
    ),
    "yahoo.fund_kept": (
        "Ręczny, demonstracyjny lub przykładowy wiersz atrybutów "
        "funduszu pozostał bez zmian."
    ),
    "yahoo.fund_unavailable": (
        "Dostawca nie podał atrybutów funduszu. Można je wpisać ręcznie."
    ),
    "yahoo.fund_provider": (
        "Atrybutów funduszu nie udało się odświeżyć. "
        "Zapisany wiersz pozostał bez zmian."
    ),
    "yahoo.provider_error": (
        "Nie udało się pobrać danych od dostawcy. Spróbuj później."
    ),
    "yahoo.partial": (
        "Zapisano częściowo: nie udało się pobrać części danych."
    ),
    "yahoo.rate_limit": (
        "Dostawca ograniczył liczbę zapytań. Spróbuj później."
    ),
    "yahoo.timeout": (
        "Zapytanie do dostawcy trwało zbyt długo. Spróbuj później."
    ),
    "yahoo.prices_refreshed": ("Notowania na watchliście zostały odświeżone."),
    "yahoo.watchlist_empty": (
        "Watchlista jest pusta, więc nie ma czego odświeżyć."
    ),
}

_ENGLISH = {
    "app_name": "Investment AI Companion",
    "language.label": "Language",
    "language.pl": "PL",
    "language.en": "EN",
    "nav.instruments": "Instruments",
    "nav.watchlist": "Watchlist",
    "nav.import": "Yahoo Import",
    "nav.primary": "Main navigation",
    "search.label": "Search instruments",
    "search.placeholder": "Ticker, ISIN, or name",
    "page.watchlist_title": "Watchlist",
    "watchlist.empty": (
        "Your watchlist is empty. Add a company with the heart on its page."
    ),
    "watchlist.go_to_instruments": "Go to the instrument list",
    "column.company": "Company",
    "column.price": "Price",
    "column.change": "Change",
    "column.trend": "3-month trend",
    "column.latest_bar": "Price date",
    "watchlist.change_since": "vs {date}",
    "watchlist.stale": "stale",
    "watchlist.stale_hint": "Price older than {days} days",
    "watchlist.no_prices": "no prices",
    "watchlist.source": "source: {source}",
    "watchlist.add": "Add to watchlist",
    "watchlist.remove": "Remove from watchlist",
    "watchlist.remove_named": "Remove {name} from watchlist",
    "research.toggle": "Notes and theses",
    "research.toggle_count": "Notes and theses ({count})",
    "research.theses": "Theses",
    "research.notes": "Notes",
    "research.no_theses": "No theses yet.",
    "research.no_active_theses": "No active theses.",
    "research.no_notes": "No notes yet.",
    "research.edited": "edited {datetime}",
    "research.since": "since {date}",
    "research.closed_on": "closed {date}",
    "research.status_active": "active",
    "research.status_closed": "closed",
    "research.closed_theses": "Closed theses ({count})",
    "research.new_note": "New note",
    "research.edit_note_named": "Edit the note from {datetime}",
    "research.delete_note_named": "Delete the note from {datetime}",
    "research.edit_thesis_named": 'Edit the thesis "{title}"',
    "research.delete_thesis_named": 'Delete the thesis "{title}"',
    "research.close_thesis_named": 'Close thesis "{title}"',
    "research.reopen_thesis_named": 'Reopen the thesis "{title}"',
    "field.thesis_title": "Title",
    "field.thesis_body": "Why I bought",
    "field.thesis_breakers": "When I sell / what breaks the thesis",
    "field.note_body": "Note text",
    "page.list_title": "Instruments",
    "page.detail_title": "Instrument details",
    "detail.facts": "Instrument facts",
    "filter.search": "Search",
    "filter.type": "Type",
    "filter.exchange": "Exchange",
    "filter.currency": "Currency",
    "filter.any": "any",
    "filter.apply": "Apply",
    "filter.clear": "Clear filters",
    "nav.skip": "Skip to main content",
    "column.ticker": "Ticker",
    "column.name": "Name",
    "column.type": "Type",
    "column.exchange": "Exchange",
    "column.currency": "Currency",
    "column.source": "Source",
    "column.as_of": "As of",
    "column.metric": "Metric",
    "badge.synthetic": "synthetic data",
    "missing": "no data",
    "list.empty": "No instruments",
    "list.results": "Results: {count}",
    "field.ticker": "Ticker",
    "field.isin": "ISIN",
    "field.name": "Name",
    "field.type": "Type",
    "field.exchange": "Exchange",
    "field.currency": "Currency",
    "field.country": "Country",
    "field.sector": "Sector",
    "field.industry": "Industry",
    "field.website": "Website",
    "field.description": "Description",
    "field.source": "Source",
    "field.as_of": "As of",
    "type.stock": "stock",
    "type.etf": "ETF",
    "type.etc": "ETC",
    "metrics.annual": "Annual figures",
    "metrics.quarterly": "Quarterly figures",
    "metrics.other": "Other periods",
    "metrics.none": "No reports",
    "fund.title": "Fund attributes",
    "fund.issuer": "Issuer",
    "fund.underlying": "Index or underlying",
    "fund.ter": "TER",
    "fund.domicile": "Domicile",
    "fund.replication": "Replication method",
    "fund.distribution": "Distribution policy",
    "fund.aum": "Assets under management",
    "fund.aum_as_of": "Assets as of",
    "price.title": "Price-derived metrics",
    "price.return_1y": "1-year price return",
    "price.return_3y": "3-year price return",
    "price.volatility": "Annualized volatility",
    "price.drawdown": "Maximum drawdown",
    "price.range": "Range",
    "price.no_prices": "no prices",
    "price.insufficient": "history too short",
    "score.title": "Instrument score",
    "score.scope": (
        "This score is for the type “{type}”. Each type has its own "
        "components and weights, so do not compare it with the score "
        "of an instrument of another type."
    ),
    "score.unavailable": (
        "The weight set could not be read, so the score is not available."
    ),
    "score.total": "Score (0–100)",
    "score.no_score": "no score",
    "score.no_score_hint": (
        "No component with a weight above 0 has usable data. "
        "This is not a score of 0."
    ),
    "score.coverage": "Coverage",
    "score.coverage_value": "{available} of {total} components",
    "score.weight_set": "Weight set",
    "score.weight_set_value": "version {version}",
    "score.weight_set_default": "version {version}, default equal weights",
    "score.scored_on": "Computed for",
    "score.oldest": "Oldest input used",
    "score.how": (
        "Each component has a score from 0 to 100, the average of its "
        "measures. The share is the component's weight divided by the "
        "sum of the weights of the components in the total. The "
        "contribution is the share times the component score. The total "
        "is the sum of the contributions. Contributions are rounded to "
        "hundredths so that they add up to the total. A component with "
        "no data is left out, and the other shares grow."
    ),
    "score.components": "Score components",
    "score.col.component": "Component or measure",
    "score.col.value": "Value",
    "score.col.normalized": "Score 0–100",
    "score.col.weight": "Weight",
    "score.col.share": "Share",
    "score.col.contribution": "Contribution",
    "score.component.profitability": "Profitability",
    "score.component.valuation": "Valuation",
    "score.component.balance_sheet": "Balance sheet",
    "score.component.growth": "Growth",
    "score.component.cost": "Cost",
    "score.component.size": "Size",
    "score.component.volatility": "Volatility",
    "score.component.max_drawdown": "Maximum drawdown",
    "score.left_out": "left out of the total",
    "score.unused": "weight 0, not in the total",
    "score.reason.stale": "data too old",
    "score.reason.not_scored": "a value this scale does not score",
    "score.reason.unsupported_currency": "currency other than {currencies}",
    "score.reason.window_too_long": (
        "price window is {days} days, more than {limit}"
    ),
    "score.source_manual": "entered by hand",
    "score.source_mixed": "mixed, see the measures",
    "score.assumptions": "Assumptions and limits",
    "score.freshness_stock": (
        "A statement ratio counts when its period ended at most {days} "
        "days before the computation date."
    ),
    "score.freshness_fund": (
        "TER and assets count for up to {fund_days} days, volatility "
        "and drawdown for up to {price_days} days before the computation "
        "date. The price window may be at most {window_days} days long."
    ),
    "score.size_fx": (
        "Size is scored only for assets in {currencies}, with no "
        "exchange rate: 1 {base} counts as 1 {quote}."
    ),
    "score.partial": (
        "With partial coverage the total rests on fewer components and "
        "says less about the instrument."
    ),
    "score.limits": (
        "The score uses only data stored in the app. It does not include "
        "news, forecasts, or events after the data dates."
    ),
    "score.scales": (
        "The scale of each measure (which value gives 0 and which gives "
        "100) is described in docs/scoring.md."
    ),
    "not_found.title": "Instrument not found",
    "not_found.body": "This identifier does not match a stored instrument.",
    "research_not_found.title": "Note or thesis not found",
    "research_not_found.back": "Back to notes and theses",
    "metric.revenue": "Revenue",
    "metric.net_income": "Net income",
    "metric.total_assets": "Total assets",
    "metric.total_liabilities": "Total liabilities",
    "metric.total_equity": "Total equity",
    "metric.roe": "ROE",
    "metric.roa": "ROA",
    "metric.gross_margin": "Gross margin",
    "metric.net_margin": "Net margin",
    "metric.current_ratio": "Current ratio",
    "metric.quick_ratio": "Quick ratio",
    "metric.debt_to_equity": "Debt to equity",
    "metric.debt_to_assets": "Debt to assets",
    "metric.asset_turnover": "Asset turnover",
    "metric.inventory_turnover": "Inventory turnover",
    "metric.revenue_growth": "Revenue growth",
    "metric.net_income_growth": "Net income growth",
    "metric.pe_ratio": "Price to earnings (P/E)",
    "metric.pb_ratio": "Price to book (P/B)",
    "metric.ev_ebitda": "EV/EBITDA",
    "action.create_company": "Add instrument",
    "action.edit_company": "Edit instrument",
    "action.delete_company": "Delete instrument",
    "action.add_metrics": "Add metrics",
    "action.edit_metrics": "Edit metrics",
    "action.add_fund": "Add attributes",
    "action.edit_fund": "Edit attributes",
    "action.delete_fund": "Delete attributes",
    "action.delete_metrics": "Delete metrics",
    "action.save": "Save",
    "action.confirm_delete": "Delete",
    "action.cancel": "Cancel",
    "action.add_note": "Add note",
    "action.edit": "Edit",
    "action.delete": "Delete",
    "action.new_thesis": "+ New thesis",
    "action.close_thesis": "Close thesis",
    "action.reopen_thesis": "Reopen",
    "page.create_company": "New instrument",
    "page.edit_company": "Edit instrument",
    "page.delete_company": "Delete instrument",
    "page.create_metrics": "New metrics",
    "page.edit_metrics": "Edit metrics",
    "page.create_fund": "New fund attributes",
    "page.edit_fund": "Edit fund attributes",
    "page.delete_fund": "Delete fund attributes",
    "page.delete_metrics": "Delete metrics",
    "form.error_summary": "Correct the highlighted fields.",
    "field.period_end": "Period end",
    "field.period_type": "Period type",
    "field.updated_at": "Last edit",
    "delete.company_warning": (
        "Deleting this company also deletes its financial metrics, "
        "notes, and theses."
    ),
    "delete.company_question": "Delete this company?",
    "delete.metrics_warning": (
        "Deleting these metrics does not delete the company."
    ),
    "delete.metrics_question": "Delete these metrics?",
    "delete.fund_warning": (
        "Deleting these attributes does not delete the instrument, "
        "its prices, notes, or theses."
    ),
    "delete.fund_question": "Delete these attributes?",
    "delete.note_question": "Delete this note?",
    "delete.thesis_question": "Delete this thesis?",
    "hint.period_end": (
        "A time with no zone is stored as UTC. "
        "Example: 2024-12-31T00:00:00."
    ),
    "hint.period_type": (
        "Up to 20 characters. The detail page groups annual and "
        "quarterly. Any other value is listed under other periods."
    ),
    "hint.period_type_locked": (
        "The period type stays as it was when these metrics were created."
    ),
    "hint.numbers": (
        "Leave a field empty when the number is missing. "
        "NaN and infinity are not numbers."
    ),
    "hint.ter": ("Enter TER as a percent from 0 to 100. 0.07 means 0.07%."),
    "hint.date": ("A date as YYYY-MM-DD, for example 2026-09-30."),
    "error.required": "This field is required.",
    "error.too_long": "This value is too long.",
    "error.max_200": "At most 200 characters.",
    "error.max_5000": "At most 5,000 characters.",
    "error.max_10000": "At most 10,000 characters.",
    "error.too_short": "This value is too short.",
    "error.ticker": (
        "Ticker must be 1 to 20 ASCII characters: "
        "letters, digits, or . _ - ^ =."
    ),
    "error.currency": "Currency must be exactly three letters.",
    "error.website": (
        "Enter an http:// or https:// address, or leave the field empty."
    ),
    "error.number": "Enter a finite number, or leave the field empty.",
    "error.amount_range": (
        "Enter an amount from -1e18 to 1e18, or leave the field empty."
    ),
    "error.ter_percent": "TER must be a percent from 0 to 100.",
    "error.date": "Enter a date, such as 2026-09-30.",
    "error.aum_needs": (
        "Enter the currency and the assets date with the amount."
    ),
    "error.aum_extra": "The assets currency and date need an amount.",
    "error.fund_exists": ("Attributes for this instrument are already saved."),
    "error.fund_delete": "Could not delete the attributes.",
    "error.datetime": ("Enter a date and time, such as 2024-12-31T00:00:00."),
    "error.invalid": "This value is not valid.",
    "error.control_char": "This field must not contain control characters.",
    "error.bidi": "This field must not contain hidden or bidi controls.",
    "error.surrogate": "This field must not contain unpaired surrogates.",
    "error.instrument_type": "Type must be STOCK, ETF, or ETC.",
    "error.duplicate_company": (
        "A company with this name or ticker already exists."
    ),
    "error.duplicate_ticker": "A company with this ticker already exists.",
    "error.duplicate_isin": "A company with this ISIN already exists.",
    "error.duplicate_metrics": (
        "Metrics for this company, period end, and period type "
        "already exist."
    ),
    "error.constraint": (
        "These values cannot be saved because they are not unique."
    ),
    "error.storage": "Could not save. Try again.",
    "error.method_title": "Method not allowed",
    "error.method_body": "This page does not accept this method.",
    "error.forbidden_title": "Request rejected",
    "error.forbidden_body": "Changes are only accepted from this site.",
    "yahoo.import_link": "Import from Yahoo",
    "yahoo.import_title": "Import an instrument from Yahoo",
    "yahoo.import_submit": "Import",
    "yahoo.refresh": "Refresh data from Yahoo",
    "yahoo.refresh_prices": "Refresh prices",
    "yahoo.terms": (
        "Yahoo Finance data, fetched through yfinance, is for personal "
        "use only. This application does not redistribute or publish it."
    ),
    "yahoo.hint_type": (
        "An ETC may be stored as a stock, because Yahoo labels it "
        "EQUITY. You can change the type on the edit form."
    ),
    "yahoo.hint_aum": (
        "Assets under management are entered by hand when Yahoo has "
        "no dated value. A missing number stays empty, and is not "
        "stored as zero."
    ),
    "yahoo.imported": "The instrument was saved.",
    "yahoo.refreshed": "The instrument data was refreshed.",
    "yahoo.no_data": "The data provider has no data for this ticker.",
    "yahoo.no_prices": "The data provider has no prices for this instrument.",
    "yahoo.no_metrics": (
        "The data provider has no TTM metrics for this stock. "
        "Missing values were not stored as zero."
    ),
    "yahoo.metrics_kept": (
        "A manual, demo, or fixture metrics row was left unchanged."
    ),
    "yahoo.fund_kept": (
        "A manual, demo, or fixture fund-attribute row was left " "unchanged."
    ),
    "yahoo.fund_unavailable": (
        "The data provider did not return fund attributes. "
        "You can enter them by hand."
    ),
    "yahoo.fund_provider": (
        "Fund attributes could not be refreshed. "
        "The stored row was left unchanged."
    ),
    "yahoo.provider_error": (
        "The data provider could not be reached. Try again later."
    ),
    "yahoo.partial": ("Saved partially: some data could not be fetched."),
    "yahoo.rate_limit": (
        "The data provider is limiting requests. Try again later."
    ),
    "yahoo.timeout": (
        "The data provider took too long to answer. Try again later."
    ),
    "yahoo.prices_refreshed": "Watchlist prices were refreshed.",
    "yahoo.watchlist_empty": (
        "The watchlist is empty, so there is nothing to refresh."
    ),
}

CATALOGS = {"pl": _POLISH, "en": _ENGLISH}


def translate(language, key, catalogs=None):
    """Return ``key`` in ``language``, falling back to Polish.

    An unknown language uses the Polish catalog. A key that English
    does not have uses the Polish text. A key that Polish does not
    have either is returned as the key, so a typo is visible and the
    page still renders.
    """
    selected_catalogs = CATALOGS if catalogs is None else catalogs
    if language not in selected_catalogs:
        language = DEFAULT_LANGUAGE
    selected = selected_catalogs.get(language, {})
    if key in selected:
        return selected[key]
    polish = selected_catalogs.get(DEFAULT_LANGUAGE, {})
    if key in polish:
        return polish[key]
    return key
