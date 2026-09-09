# SOURCES.md. Viliusta MSD naujų puslapių turinio šaltiniai

Sudaryta: 2026-09-06. Taisyklė, pagal kurią dirbta: nė vienas faktinis sakinys apie jos verslą,
technikas, medžiagas, kainas, procesą, vietas, skaičius ar prekės ženklus nėra sugalvotas.
Kiekvienas `"text"` ir kiekvienas `{"k","v"}` faktas `content/*.json` failuose turi `_src` lauką.
`"adapted": true` reiškia redakcinį taisymą (rašybos klaida, skyryba, emoji ir grotažymių šalinimas,
`e` → `€`, `m2` → `m²`, dviejų jos sakinių sujungimas). Turinys iš esamo `index.html` NENAUDOTAS
kaip faktų šaltinis, išskyrus JSON-LD atsiliepimus.

---

## 1. Naudoti šaltiniai

### 1.1 Wayback Machine, viliusta.lt (jos pačios svetainė, stovėjo 2024-03 → 2026-01)

Ištraukta 2026-09-06. Svetainė buvo Zyro/Astro konstruktoriaus, matomas tekstas gyveno
escapintame JSON bloke (`page-data`), todėl paprastas HTML tekstas grąžindavo tik `<title>`
ir `<meta description>`. Naudota: `html.unescape` + `html.parser`, blokai skaitymo tvarka
(desktop `top`, `left`). Nuotraukų failų vardai palikti kaip `[IMG] ... file=…` eilutės.

| Failas | Snapshot URL | Timestamp |
|---|---|---|
| `data/wayback/index.txt` | https://web.archive.org/web/20260107002555id_/https://www.viliusta.lt/ | 20260107002555 |
| `data/wayback/apie.txt` | https://web.archive.org/web/20250906080757id_/https://viliusta.lt/apie | 20250906080757 |
| `data/wayback/paslaugos.txt` | https://web.archive.org/web/20250906061501id_/https://viliusta.lt/paslaugos | 20250906061501 |
| `data/wayback/sienu-dekoras.txt` | https://web.archive.org/web/20250906074425id_/https://viliusta.lt/sienu-dekoras | 20250906074425 |
| `data/wayback/dekoratyvinis-tinkavimas.txt` | https://web.archive.org/web/20260106141253id_/https://www.viliusta.lt/dekoratyvinis-tinkavimas | 20260106141253 |

CDX patikra (`viliusta.lt*`, statusas 200, text/html) rado lygiai šešis unikalius puslapius:
`/`, `/apie`, `/paslaugos`, `/sienu-dekoras`, `/dekoratyvinis-tinkavimas`, `/kontaktai`.
`/kontaktai` nefetchintas: užduotyje neprašytas, o kontaktai kartojasi visų kitų puslapių apačioje.

Kas iš jų paimta:
- `/apie` → `medziagos.json` lead ir intro (Italija, sertifikuota įmonė, produktų savybės, medžiagų įvairovė).
- `/paslaugos` → `technikos.json` intro ir `dekoratyvinis-tinkas`, `dekoratyvinis-dazymas`,
  `mikrocementas` (I-BETON) tekstai; `medziagos.json` 10 dažų savybių punktų (pažodžiui).
- `/sienu-dekoras` → `medziagos.json` ARTECO, KLONDIKE, MAVERIC, SABULADOR, VALSETIN, E-VOLUTION aprašai.
- `/dekoratyvinis-tinkavimas` → „Sienų tinkavimas dekoratyviniais tinkais“, „Industrinio stiliaus betono imitacija“,
  „Galutinės kainos derinamos individualiai“.
- `/` → „Daugybę raštų, spalvų ir reljefų turime padarytuose pavyzdžiuose bei paletėse su tikromis tekstūromis“.

### 1.2 paslaugos.lt (gyvas puslapis)

`https://paslaugos.lt/mb-viliusta-msd-mi634`, patikrinta 2026-09-05 (`facts_verify.md`, CHECK A;
HTTP 200, gauta 2026-09-05T14:53:35Z). Iš čia paimta:

- Šešios kainos, sutampančios ir su matomu tekstu, ir su JSON-LD `hasOfferCatalog`:
  Uolų imitacijos „Kaina nuo 85 €“ (be m2), Molio tinkas „nuo 15 € už m2“,
  Dekoratyvinis tinkavimas „nuo 40 € už m2“, Dekoratyvinis dažymas „nuo 27 € už m2“,
  Židinių apdaila „nuo 50 € už m2“, Sienų dekoravimas „nuo 25 € už m2“.
  Antraštė puslapyje: „Teikiamos paslaugos (6)“.
- Reitingas 5,0 pagal 3 atsiliepimus (`aggregateRating` ratingValue 5, reviewCount 3).
- Sertifikatai (1).

### 1.3 `data/captions.txt` (255 Instagram aprašai, 2023-02-15 → 2026-08-08)

Eilutė N = posto N aprašas `data/ig-manifest.json` tvarka; kiekvienoje eilutėje jau yra
`[kodas] data`. Patikrinta, kad eilučių numeriai sutampa su `ig-manifest.json` postais.
Citavimo formatas failuose: `captions.txt:<eilutė> (<data>, post <kodas>)`.

Panaudota 90 eilučių iš 255:

2, 4, 9, 14, 15, 18, 19, 20, 21, 22, 23, 26, 30, 33, 38, 40, 42, 43, 51, 52, 53, 55, 57,
63, 64, 68, 70, 74, 76, 78, 87, 91, 93, 100, 101, 104, 107, 109, 114, 117, 124, 125, 128,
131, 133, 135, 151, 154, 161, 163, 164, 166, 167, 169, 170, 173, 174, 179, 182, 185, 193,
195, 200, 210, 211, 215, 216, 219, 223, 224, 225, 226, 227, 231, 232, 233, 234, 236, 237,
240, 241, 242, 244, 245, 246, 248, 249, 250, 251, 253.

### 1.4 `index.html` (esama pagrindinio puslapio versija)

Naudota TIK JSON-LD `review` blokui (`index.html:42-44`), kuris sutampa su paslaugos.lt
atsiliepimais. Matomas atsiliepimų tekstas puslapyje NENAUDOTAS, žr. REJECTED.

---

## 2. Sprendimai, kuriuos verta žinoti

### 2.1 `deep_page` sprendimai

Taisyklė: `true` tik kai technika turi ≥3 atskirus šaltiniais paremtus sakinius PO santraukos
IR nuotraukų auditas rodo ≥8 nuotraukas (`sources_audit.md`, 3 skyriaus lentelė).

| Technika | Sakinių po santraukos | Foto (auditas) | deep_page | Kodėl |
|---|---|---|---|---|
| `uolu-imitacija` | 20 | 76 | **true** | Abu vartai praeiti su dideliu atsargos ribu. |
| `molio-tinkas` | 21 | 65 | **true** | Abu vartai praeiti. |
| `dekoratyvinis-tinkas` | 22 | 99 | **true** | Abu vartai praeiti; papildomai turi 4 „mentions“. |
| `betono-imitacija` | 12 | 13 | **true** | Praeina abu vartus (13 ≥ 8). Auditas ją vadino „ribine“ galerijai, bet pagal duotą taisyklę ji praeina; tekstų yra tikrai (du pilni jos aprašai, :225 ir :246). |
| `teksturiniai-paveikslai` | 14 | 13 | **true** | Praeina abu vartus. Turi net matmenis iš jos pačios (:74 ~117×118 cm, :182 didysis 140 cm). Silpnoji vieta: tik 8 postai, todėl galutinį žodį turi nuotraukų agentas. |
| `mikrocementas` | 3 | 11 | **false** | Krenta prie teksto vartų: po santraukos lieka I-BETON sakinys iš `/paslaugos`, :21 ir :128. Nuotraukų pakaktų, teksto ne. |
| `dekoratyvinis-dazymas` | 10 | 7 | **false** | Teksto yra daugiausia iš visų (pilnas `/paslaugos` skyrius + 10 savybių punktų), bet **krenta prie nuotraukų vartų: 7 < 8**. Jei nuotraukų agentas priskirs ≥8 kadrus, verta perjungti į `true`, tekstas jau paruoštas `paragraphs` ir `examples` laukuose. |
| `zidiniu-apdaila` | 3 | 16 | **false** | Nuotraukų yra (16), bet ji techniką prozoje įvardija tik dukart (:9, :101) plius :179. Po santraukos lieka 2 sakiniai. |

Perspėjimas: nuotraukų skaičiai paimti iš `sources_audit.md`. Nuotraukas lygiagrečiai tvarko kitas
agentas. Jei jo priskyrimas skirsis, `betono-imitacija` ir `teksturiniai-paveikslai` gali nukristi,
o `dekoratyvinis-dazymas` pakilti.

### 2.2 Kainos

`technikos.json` `price` laukas užpildytas tik ten, kur gyvame paslaugos.lt sąraše yra 1:1 paslauga:
uola, molis, dekoratyvinis tinkas, dekoratyvinis dažymas, židiniai. `null` yra ties
`betono-imitacija`, `teksturiniai-paveikslai` ir `mikrocementas`.

`Sienų dekoravimas nuo 25 €/m²` (`kainos.json` šeštoji eilutė) prie `teksturiniai-paveikslai`
NEPRISKIRTA. Sąlyga buvo priskirti tik jei paslaugos.lt paslaugos aprašas jas susieja; to aprašo
`facts_verify.md` neturi, o iš naujo gyvo puslapio netraukiau. Todėl `"technique": null`.

### 2.3 Reljefo storis „2–10 cm“

`uolu-imitacija` faktas `Reljefas: 2–10 cm` yra jos pačios paskelbtų atvejų rėžis, ne naujas skaičius.
Atvejai: ~2–4 cm (:125), ~3 cm (:109), 3–4 cm (:215), ~5 cm (:185), 5–8 cm (:30), ~5–10 cm (:9),
~7–8 cm (:174). Pažymėta `"adapted": true` ir `_note`. Jei norima visiško tikslumo, HTML gali rodyti
atskirus atvejus, ne rėžį.

---

## 3. REJECTED: rasta, bet į puslapius neįdėta

1. **Senasis viliusta.lt kainoraštis.** Uolos imitacija nuo 70 €/m², METEOR 10 nuo 50 €/m²,
   Rūdžių efektas nuo 45 €/m², Betono imitacija nuo 30 €/m², ARTECO / KLONDIKE / MAVERIC /
   SABULADOR / VALSETIN po 25 €/m², E-VOLUTION nuo 20 €/m², I-BETON nuo 80 €/m².
   **Priežastis:** prieštarauja gyvam paslaugos.lt sąrašui (85 vs 70 už uolą; 15 už molį yra
   žemiau visų jos senų skaičių). Du kainoraščiai viename projekte reikštų du skirtingus pažadus
   klientui. Į puslapius eina TIK šešios gyvos paslaugos.lt kainos.
2. **„į kainą įtrauktos ir medžiagų kainos“ / „medžiagos įskaičiuotos“.** To paties seno kainoraščio
   sąlyga. Ar ji galioja dabartinėms šešioms kainoms, nežinoma. Neskelbiama.
3. **„nurodytos preliminarios darbų kainos kartu su medžiagomis nuo 20 m2“** (`/paslaugos`).
   Minimalus 20 m² užsakymas. Ta pati problema: sena sąlyga prie naujų kainų. Neskelbiama.
4. **17 €/m²** (`captions.txt:241`, 2023-05-23, „Kvadratinio metro kaina su darbais nuo 17 e“).
   Vienintelė kaina visuose 255 aprašuose, bet 2023 m. ir žemesnė už dabartinę. Iš to posto paimtas
   tik sakinys „skaičiuojama pagal individualų projektą“.
5. **Antras telefonas +37068090102.** Yra visų senos svetainės puslapių apačioje. Į `site.json`
   neįtrauktas: užduotyje nurodytas vienas numeris, o paslaugos.lt šiandien rodo dar trečią
   (+370 663 90835, paslaugos.lt peradresavimo numeris). Trys numeriai viename projekte reikalauja
   jos sprendimo.
6. **Adresas „Kaune, Raudondvario pl. 101-3A“** (`captions.txt:238`, 2023-05-27). 2023 m. duomuo,
   o `site.json` sako Giraitė, Kauno r. Neskelbiama, kol nepatvirtinta. Su tuo susijęs ir
   paslaugos.lt sakinys „Kaune turime dirbtuves, kur galite atvykti gyvai apžiūrėti eskizus“,
   ir `captions.txt:198` „Daugiau padarytų eskizų galite pamatyt atvykę pas mus“, ir
   `captions.txt:252` „Norinčius kviečiam į svečius“. Dirbtuvių faktas yra realus, bet adresas kitas.
7. **Rūdžių efektas.** Senoje svetainėje turi tik pavadinimą ir kainą (45 €/m²). Instagrame
   0 postų, 0 nuotraukų, jokio aprašo. Į `technikos.json` neįtraukta net kaip `mentions`.
8. **Marmuro imitacija.** Vienintelis šaltinis, `captions.txt:66`, yra jos grotažymė
   `#marmuroimitacija`; proza sako tik „detalės iš arti“. 1 nuotrauka. Per plona net paminėjimui.
9. **MAVERIC ir VALSETIN statusas.** Aprašai paimti į `medziagos.json` `brand_notes`, nes tai jos
   pačios tekstai, bet nežinoma, ar 2026 m. ji vis dar su jais dirba. Klausimas jai (žr. 4 skyrių).
10. **„Kitos paslaugos“ sąrašas** (`/paslaugos`): santechnikos darbai, dažymas, glaistymas,
    plytelių klojimas, griovimo darbai, suvirinimo darbai, „darbų kainos teirautis individualiai“.
    Neįdėta: keturi nauji puslapiai yra apie sienų dekorą, o šis sąrašas paverstų ją bendrastatybine
    įmone. Taip pat neaišku, ar 2026 m. dar aktualu.
11. **„6 metai patirties“** (`index.html:299` ir `dl.facts`). Neatsekama nė viename jos šaltinyje.
    Į naujus puslapius nekeliama. Rekomenduoju pašalinti ir iš pagrindinio puslapio arba paklausti jos.
12. **`captions.txt:178`** (2024-08-27, betono plokščių šveitimas, defektų taisymas, grunto ir lako
    parinkimas). Tai jos **patarimas kitiems**, kaip apdirbti betono plokštes ar klojinius, ne jos
    darbo su kliento siena procesas. Buvau įdėjęs prie `betono-imitacija` proceso ir sąmoningai
    išėmiau: būtų buvęs klaidingas priskyrimas.
13. **Matomi atsiliepimų tekstai `index.html:306-315`.** Skiriasi nuo JSON-LD ir nuo paslaugos.lt:
    - Ernestui pridėtas antras sakinys „Tinkui išdžiuvus liko viena dėmelė: pranešiau, ir kitą dieną
      meistrai atvyko ir sutvarkė“, kurio nėra nei JSON-LD, nei patikrintame paslaugos.lt tekste.
    - Estellai pridėta „siena neatrodo per grubi, bet atkreipia dėmesį“.
    - Estellos metai nurodyti 2023, nors `datePublished` yra 2024-02-22.
    Į `site.json` sudėti JSON-LD tekstai pažodžiui su teisingais metais.
14. **Paslaugų etiketės prie atsiliepimų** („dekoratyvinis tinkavimas“ Ernestui, „sienų dekoravimas“
    Vaidui). Nei atsiliepimo tekste, nei paslaugos.lt duomenyse paslauga neįvardyta.
    `site.json` juose `"service": null`. Estellai palikta, nes ji pati sako „dekoratyvinio tinko ir
    uolos imitacijos darbai“.
15. **„Sienų paruošimas“ kaip puslapis.** Medžiagos praktiškai nėra: 255 aprašuose tema
    nefigūruoja, senoje svetainėje yra vienas šalutinis sakinio gabalas („juos tinkamai paruošus“,
    KLONDIKE aprašas). Puslapio iš jos medžiagos pastatyti neįmanoma. Klausimai 4.1 skyriuje.
16. **Priežiūros skyrelis.** `medziagos.json` `care` turi tik du sakinius (:179, :249), nes daugiau
    jos medžiagoje NĖRA. Nieko nepridėta.
17. **paslaugos.lt profilio tekstas** („Dirbame visoje Lietuvoje tik su sertifikuotomis priemonėmis.
    Bendradarbiaujame su dizaineriais. Dirbame su sutartimis, rašome sąskaitas...“) į naujus
    puslapius nedėtas, nes keturių puslapių struktūroje jam nėra vietos. Jis realus ir citavimui
    tinkamas, jei prireiktų „Apie“ blokui.

---

## 4. QUESTIONS: klausimai, į kuriuos gali atsakyti tik Vilma

Sugrupuota pagal puslapį. Rekomenduoju siųsti keturiais trumpais blokais, ne viena anketa.

### 4.1 Sienų paruošimas (blokuoja visą puslapį, be atsakymų puslapio nebus)

1. Kokios būklės siena turi būti Jums atvykstant: nuglaistyta ir nugruntuota, ar pakanka
   tinkuotos arba plytų? Ar priimate sienas su tapetais, dažais, plytelėmis?
2. Ar gruntuojate patys, ar tai statybininkų darbas? Jei patys, ar gruntas įskaičiuotas į m² kainą?
3. Kokį didžiausią sienos nelygumą toleruojate ir ką darote, jei siena nelygesnė: imate priemoką
   ar atsisakote darbo?
4. Ar yra drėgmės reikalavimas (naujas tinkas, šviežias betonas, naujas namas)? Kiek laiko siena
   turi džiūti iki Jūsų atvykimo?
5. Ką klientas turi paruošti patalpoje: ar išnešti baldai, ar uždengtos grindys, ar reikia
   elektros, šviesos, šildymo? Ar patalpoje tuo pat metu gali dirbti kiti meistrai?
6. Kiek laiko džiūsta Jūsų danga ir po kiek laiko galima statyti baldus, montuoti apšvietimą
   ar naudotis vonia?

### 4.2 Kainos

1. Ar į šešias paslaugos.lt kainas (85 / 15 / 40 / 27 / 50 / 25) įskaičiuotos medžiagos?
   Senoje svetainėje buvo parašyta, kad taip, bet ten kainos kitokios.
2. Ar dar galioja minimalus 20 m² užsakymas? Jei ne, ar mažesniems plotams yra minimalus
   mokestis ir koks?
3. Ar gruntas ir apsauginis lakas įskaičiuoti, ar skaičiuojami atskirai?
4. Kaip apmokestinamas atvykimas už Kauno ribų: įskaičiuota, km įkainis, ar priklauso nuo ploto?
5. Nuo ko konkrečiai kyla kaina virš „nuo“: reljefo storio, sienos aukščio, spalvų kiekio,
   ar eskizo sudėtingumo? Duokite 2–3 realius pavyzdžius, pvz. „20 m² lygaus molio kainuoja X“.
6. Uolų imitacijos kaina paslaugos.lt nurodyta be „už m2“ (85 €), visos kitos su „už m2“.
   Ar 85 € yra už kvadratinį metrą, ar minimalus užsakymo mokestis?
7. Ką tiksliai apima paslaugos.lt eilutė „Sienų dekoravimas nuo 25 €/m²“? Ar į ją patenka
   tekstūriniai paveikslai, ar tai atskiras produktas su savo kaina?
8. Ar tekstūrinius paveikslus parduodate atskirai (dydžiai, kaina), ar tik kaip projekto dalį?

### 4.3 Technikos

1. Kurias technikas siūlote 2026 m.? Ar rūdžių efektas dar aktualus, ar jį galutinai išbraukiam?
2. Ar galite peržiūrėti nuotraukų sąrašą ir prie kiekvieno projekto pažymėti techniką?
   Užtenka po 6–10 kadrų technikai. Labiausiai trūksta židinių, betono imitacijos,
   mikrocemento ir dekoratyvinio dažymo priskyrimų.
3. Kiek laiko trunka vienas objektas nuo eskizo iki pabaigos ir kiek dienų dirbate vietoje?
   Vienintelis skaičius, kurį turime, yra Jūsų pačios „MAX pokytis per tris dienas“.
4. Kur kuri technika NETINKA? Pvz. ar uolos imitacija tinka vonioje su dušu, ar molis virtuvėje
   prie viryklės?
5. Ar židinių apdailai visada naudojate Valpaint Meteor? Kokia temperatūra ir koks atstumas
   nuo ugnies leistinas?
6. Ar mikrocementą (CimentArt, I-BETON) klojate ir ant grindų, ar tik ant sienų?

### 4.4 Medžiagos

1. Kaip klientas prižiūri gatavą sieną: ar galima valyti drėgna šluoste, kokiomis priemonėmis,
   ko negalima? Turime tik du Jūsų sakinius apie lakavimą.
2. Kada rekomenduojate papildomą laką ar apsaugą (vonia, virtuvė, koridorius, vaikų kambarys)
   ir kiek tai kainuoja?
3. Ar molio tinkas plaunamas ir atsparus drėgmei, ar tik „kvėpuojantis“? Kur jo nesiūlote?
4. Kokį sertifikatą turite („Esame sertifikuota įmonė“, paslaugos.lt „Sertifikatai (1)“):
   kieno išduotas ir ką apima? Ar galima jį rodyti svetainėje?
5. Ar ARTECO, KLONDIKE, MAVERIC, SABULADOR, VALSETIN, Dhibli, Fosil, E-VOLUTION dar naudojami
   2026 m., ar sąrašą reikia trumpinti?
6. Ar duodate garantiją darbui ir medžiagoms? Kiek metų ir ką ji apima?

### 4.5 Kontaktai ir bendrieji

1. Kuris telefonas turi būti svetainėje: +370 620 28824, +370 680 90102, ar abu?
   (paslaugos.lt rodo trečią, +370 663 90835, bet tai jų peradresavimo numeris.)
2. Ar dirbtuvės Kaune vis dar Raudondvario pl. 101-3A, ar adresas pasikeitė?
   Ar norite, kad adresas būtų viešas su kvietimu atvykti apžiūrėti eskizų?
3. Iš kur atsirado „6 metai patirties“ dabartiniame puslapyje? Kiek metų iš tikrųjų dirbate?
4. Ar galime skelbti, kad dirbate su interjero dizaineriais ir kviečiate architektus
   bendradarbiauti (tai buvo Jūsų senoje svetainėje)?
