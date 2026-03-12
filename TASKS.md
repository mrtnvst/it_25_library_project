* raamatu andmete muutmine
* täiendav otsing või filter
* statistika
* andmete eksport
* täiendav valideerimine

# Kuidas muutmise funktsioon võiks töötada

Soovitatav töövoog:

1. kasutaja valib tabelist ühe raamatu
2. programm loeb valitud raamatu ID
3. vormiväljad täidetakse selle raamatu andmetega
4. kasutaja muudab välju
5. kasutaja vajutab nuppu **Salvesta muudatused**
6. programm uuendab raamatu andmeid
7. tabel värskendatakse
8. andmed salvestatakse JSON faili

---

# Vihjed muutmise osa jaoks

Vaata järgmisi faile:

* `gui/list_panel.py`
* `gui/form_panel.py`
* `gui/app.py`
* `services/library_service.py`

Sealt leiad:

* tabeli valiku
* vormi väljad
* rakenduse loogika
Mõtle järgmistele küsimustele:
* kuidas saada **valitud raamatu ID**
* kuidas täita vorm **olemasolevate andmetega**
* kuidas eristada **lisamise ja muutmise režiimi**
* kuidas uuendada objekti `Book`
* kuidas salvestada muudatused JSON faili
## 7. Aasta vahemiku kontroll

Kontrolli, et raamatu aasta oleks mõistlikus vahemikus.
* raamatu andmete muutmine
* täiendav otsing või filter
* statistika
* andmete eksport
* täiendav valideerimine
