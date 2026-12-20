import sqlite3

class BazaDanych:

    def polacz(self):
        self.polaczenie = sqlite3.connect("kasetyvhs.db")
        self.cursor = self.polaczenie.cursor()
    try:
        def utworz_tabele(self):
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS uzytkownicy (
                    id_uzytkownika INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT NOT NULL,
                    haslo TEXT NOT NULL,
                    typ_uzytkownika TEXT NOT NULL
                )
            """)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS kasety (
                    id_kasety INTEGER PRIMARY KEY AUTOINCREMENT,
                    tytul TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    rok INTEGER
                )
            """)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS wypozyczenia (
                    id_wypozyczenia INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_uzytkownika INTEGER,
                    id_kasety INTEGER,
                    status INTEGER DEFAULT 1,

                    FOREIGN KEY (id_uzytkownika)
                    REFERENCES uzytkownicy(id_uzytkownika),

                    FOREIGN KEY (id_kasety)
                    REFERENCES kasety(id_kasety)
                )
            """)
            self.polaczenie.commit()
    except sqlite3.Error:
        print("Blad: Nie dodaje bazy")

    def zamknij(self):
            uzytkownicy = [
                ('jacoby_ura','haslo123','Admin'),
                ('mammon','makowiec2137','Admin'),
                ('toby_nicedalo','mandarynka007','Klient'),
                ('nate_higerson','kluski111','Klient'),
                ('kate_briate','kukurydza2115','Klient'),
                ('toje_aluminium','klasky345','Klient')
            ]

            self.cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_login
                ON uzytkownicy(login)
            """)
            
            self.cursor.executemany("""
                INSERT OR IGNORE INTO uzytkownicy (login, haslo, typ_uzytkownika)
                VALUES (?, ?, ?)
            """, uzytkownicy)

            self.polaczenie.commit()
            print("Dodano użytkowników!")
            

class Wypozyczalnia:

    def dodaj_kasete(self, baza):
        try:
            tytul = input("Podaj tytul: ")
            autor = input("Podaj autora: ")
            rok = int(input("Podaj rok wydania: "))

            if not tytul.strip() or not autor.strip():
                print("Tytul i autor nie moga byc puste!")
                return

            baza.cursor.execute("""
                INSERT OR IGNORE INTO kasety
                (tytul, autor, rok)
                VALUES (?, ?, ?)
            """, (tytul, autor, rok))

            baza.polaczenie.commit()
            print("Dodano kasety!")

        except ValueError:
            print("Rok musi byc liczba!")

        except sqlite3.Error as blad:
            print("Blad bazy danych:", blad)

    def usun_kasety(self, baza):
        try:
            id_kasety = int(input("Podaj ID kasety: "))

            baza.cursor.execute(
                "DELETE FROM kasety WHERE id_kasety = ?",
                (id_kasety,)
            )

            baza.polaczenie.commit()

            if baza.cursor.rowcount > 0:
                print("Usunieto kasety.")
            else:
                print("Nie znaleziono kasety.")

        except ValueError:
            print("ID musi byc liczba!")

    def wyszukaj_kasety(self, baza):
        tytul = input("Podaj tytul do wyszukania: ")

        baza.cursor.execute(
            "SELECT * FROM kasety WHERE tytul LIKE ?",
            ('%' + tytul + '%',)
        )

        wyniki = baza.cursor.fetchall()

        if wyniki:
            for kasety in wyniki:
                print(kasety)
        else:
            print("Nie znaleziono kasety.")

    def wyswietl_kasety(self, baza):
        try:
            baza.cursor.execute("""
                SELECT 
                    kasety.id_kasety,
                    kasety.tytul,
                    kasety.autor,
                    kasety.rok,
                    wypozyczenia.status
                FROM kasety
                LEFT JOIN wypozyczenia
                ON kasety.id_kasety = wypozyczenia.id_kasety
            """)

            kaseta = baza.cursor.fetchall()

            if not kaseta:
                print("Brak kasety w sklepie!")
                return

            for kaseta in kaseta:
                if kaseta[4] == 1:
                    status = "Wypozyczona"
                else:
                    status = "Dostepna"

                print("--------------------------------")
                print("ID:", kaseta[0])
                print("Tytul:", kaseta[1])
                print("Autor:", kaseta[2])
                print("Rok:", kaseta[3])
                print("Status:", status)

        except sqlite3.Error as blad:
            print("Blad bazy danych:", blad)
    
    def wypozycz_kasety(self, baza):
        try:
            id_uzytkownika = int(input("Podaj ID uzytkownika: "))
            id_kasety = int(input("Podaj ID kasety: "))

            baza.cursor.execute(
                "SELECT id_kasety FROM kasety WHERE id_kasety = ?",
                (id_kasety,)
            )

            if baza.cursor.fetchone() is None:
                print("Nie ma takiej kasety!")
                return

            baza.cursor.execute("""
                SELECT id_wypozyczenia
                FROM wypozyczenia
                WHERE id_kasety = ? AND status = 1
            """, (id_kasety,))

            if baza.cursor.fetchone():
                print("Kasety jest juz wypozyczona!")
                return

            baza.cursor.execute("""
                INSERT INTO wypozyczenia
                (id_uzytkownika, id_kasety, status)
                VALUES (?, ?, 1)
            """, (id_uzytkownika, id_kasety))

            baza.polaczenie.commit()
            print("Wypozyczono kasety!")

        except ValueError:
            print("ID musi byc liczba!")

        except sqlite3.Error as blad:
            print("Blad bazy danych:", blad)

    def zwroc_kasety(self, baza):
        try:
            id_kasety = int(input("Podaj ID kasety do zwrotu: "))

            baza.cursor.execute("""
                UPDATE wypozyczenia
                SET status = 0
                WHERE id_kasety = ? AND status = 1
            """, (id_kasety,))

            baza.polaczenie.commit()

            if baza.cursor.rowcount > 0:
                print("Zwrócono kasety!")
            else:
                print("Kasety nie jest wypozyczona!")

        except ValueError:
            print("ID musi byc liczba!")

        except sqlite3.Error as blad:
            print("Blad bazy danych:", blad)

    def edytuj_kasety(self, baza):
        try:
            id_kasety = int(input("Podaj ID kasety: "))
            nowy_autor = input("Podaj nowego autora: ")
            nowy_tytul = input("Podaj nowy tytul: ")

            baza.cursor.execute("""
                UPDATE kasety
                SET tytul = ?, autor = ?
                WHERE id_kasety = ?
            """, (nowy_tytul, nowy_autor, id_kasety))

            baza.polaczenie.commit()

            if baza.cursor.rowcount > 0:
                print("Zmieniono dane kasety.")
            else:
                print("Nie znaleziono kasety.")

        except ValueError:
            print("ID musi byc liczba!")

    def liczba_kasety(self, baza):
        baza.cursor.execute("SELECT COUNT(*) FROM kasety")
        wynik = baza.cursor.fetchone()

        print("Liczba kasety:", wynik[0])

def logowanie():
    baza = BazaDanych()
    baza.polacz()
    baza.utworz_tabele()

    login = input("Podaj login: ")
    haslo = input("Podaj haslo: ")

    baza.cursor.execute("""
        SELECT typ_uzytkownika
        FROM uzytkownicy
        WHERE login = ? AND haslo = ?
    """, (login, haslo))

    wynik = baza.cursor.fetchone()
    baza.zamknij()

    if wynik:
        print("Zalogowano pomyslnie!")

        if wynik[0] == "Admin":
            menu_admina()

        elif wynik[0] == "Klient":
            menu_uzytkownika2()

    else:
        print("Niepoprawny login lub haslo!")

def menu_glowne():
    while True:
        print("\n-+-+-+- WYPOŻYCZALNIA -+-+-+-")
        print("1. Logowanie")
        print("0. Wyjscie")
        print("-------------------------------")

        wybor = input("Wybierz opcje: ")

        if wybor == "1":
            logowanie()

        elif wybor == "0":
            print("Zamykanie programu...")
            break

        else:
            print("Nieprawidlowa opcja!")

def menu_uzytkownika2():

    baza = BazaDanych()
    wypozyczalnia = Wypozyczalnia()

    baza.polacz()
    baza.utworz_tabele()

    while True:
        print("\n-+-+-+- MENU UZYTKOWNIKA -+-+-+-")
        print("1. Wyswietl kasety")
        print("2. Wyszukaj kasety")
        print("3. Wypozycz kasety")
        print("4. Zwroc kasety")
        print("0. Wyjscie")
        print("----------------------------------")

        wybor = input("Wybierz opcje: ")

        if wybor == "1":
            wypozyczalnia.wyswietl_kasety(baza)

        elif wybor == "2":
            wypozyczalnia.wyszukaj_kasety(baza)

        elif wybor == "3":
            wypozyczalnia.wypozycz_kasety(baza)

        elif wybor == "4":
            wypozyczalnia.zwroc_kasety(baza)

        elif wybor == "0":
            print("Zamykanie menu...")
            baza.zamknij()
            break

        else:
            print("Nieprawidlowa opcja!")

def menu_admina():

    baza = BazaDanych()
    wypozyczalnia = Wypozyczalnia()

    baza.polacz()
    baza.utworz_tabele()

    while True:
        print("\n-+-+-+- MENU ADMINA -+-+-+-")
        print("1. Dodaj kasety")
        print("2. Usun kasety")
        print("3. Wyszukaj kasety")
        print("4. Wyswietl kasety")
        print("5. Wypozycz kasety")
        print("6. Zwroc kasety")
        print("7. Policz kasety")
        print("8. Edytuj kasety")
        print("0. Wyjscie")
        print("------------------------------")

        wybor = input("Wybierz opcje: ")

        if wybor == "1":
            wypozyczalnia.dodaj_kasete(baza)

        elif wybor == "2":
            wypozyczalnia.usun_kasety(baza)

        elif wybor == "3":
            wypozyczalnia.wyszukaj_kasety(baza)

        elif wybor == "4":
            wypozyczalnia.wyswietl_kasety(baza)

        elif wybor == "5":
            wypozyczalnia.wypozycz_kasety(baza)

        elif wybor == "6":
            wypozyczalnia.zwroc_kasety(baza)

        elif wybor == "7":
            wypozyczalnia.liczba_kasety(baza)

        elif wybor == "8":
            wypozyczalnia.edytuj_kasety(baza)

        elif wybor == "0":
            print("Zamykanie programu...")
            baza.zamknij()
            break

        else:
            print("Nieprawidlowa opcja!")

menu_glowne()
