HASZNÁLATI ÚTMUTATÓ

Ez az útmutató röviden és közérthetően elmagyarázza, mire jó az alkalmazás, és hogyan használhatod a különböző URL-eket a képek megjelenítéséhez.

Mi ez?
- Egy szolgáltatás, amely Google Drive-on tárolt képeket szolgál ki. Ha van egy Drive link vagy Drive fájl azonosítója (file ID), a szolgáltatás gyors, megosztható URL-t ad a kép megjelenítéséhez.

Fontos tudnivaló
- A szolgáltatás csak azokat a fájlokat tudja kiszolgálni, amelyekhez a rendszer szolgáltatás-fiókja (Service Account) hozzáfér. Ha a fájl nem megosztott vagy nincs jogosultság, a kép nem jelenik meg.

Hogyan találom meg a Drive file ID-t?
1. Nyisd meg a fájlt a Google Drive-ban.
2. Kattints a 'Megosztás' → 'Link lekérése' menüpontra.
3. A link általában így néz ki: https://drive.google.com/file/d/FILE_ID/view — a `FILE_ID` a kód, amit ebből a linkből kimásolsz.

Gyors használat: egyszerű másolás-beillesztés (URL-átirányítás)
- Nem kell kézzel kinyerned a `FILE_ID`-t: egyszerűen másold be a teljes Drive linket a szolgáltatás címéhez!
- Példa: ha a Drive linked így néz ki:
  `https://drive.google.com/file/d/1AbCdEfGhIjK/view?usp=sharing`
  akkor beírhatod a böngészőbe ezt is:
  `https://img.somer.hu/https://drive.google.com/file/d/1AbCdEfGhIjK/view?usp=sharing`
  A szolgáltatás automatikusan kinyeri belőle a `FILE_ID`-t és átirányít a megfelelő `/id/FILE_ID/` URL-re.

Ez a módszer gyorsabb és kényelmesebb a nem technikai felhasználóknak: csak másolj és illessz be egy teljes Drive linket az `img.somer.hu/` mögé.

Példák: hogyan használd az URL-eket
- Eredeti kép (pontosan ugyanaz):
  https://img.somer.hu/id/FILE_ID/

- Szélesség-alapú kicsinyítés (például 400px széles):
  https://img.somer.hu/id/FILE_ID/w/400

- Magasság-alapú kicsinyítés (például 300px magas):
  https://img.somer.hu/id/FILE_ID/h/300

- Kivágott, pontos méret (cover-fit) — pl. 400×300:
  https://img.somer.hu/id/FILE_ID/400/300

Használat egyszerűen (lépésről lépésre)
1. Szerezz be egy Drive linket, és másold ki a `FILE_ID` részt.
2. Válassz egy fenti URL-formátumot (eredeti, w, h vagy cover-fit).
3. Illeszd be a böngésző címsorába és nyomj Enter-t — a kép meg fog jelenni.
4. Ha weboldalba szeretnéd beilleszteni, használd az URL-t az `<img src="..."></img>` attribútumban.

Mire számíts, ha nem működik?
- 404: A fájl nem található vagy a szolgáltatás fiókja nem fér hozzá. Ellenőrizd a `FILE_ID`-t és a Drive megosztási beállításokat.
- 413: A fájl túl nagy a feldolgozáshoz.
- 415: A kért átméretezés nem támogatott a fájl formátuma miatt.
- 500: Belső hiba — másold ki az URL-t és fordulj a fejlesztőhöz.

Gyakori tippek
- Először mindig próbáld ki az `/id/FILE_ID/` URL-t (az eredeti fájlt). Ha ez működik, a többi opció is működni fog.
- Ha egy kép nem jelenik meg, ellenőrizd, hogy a Drive fájl meg van-e osztva (legalább megtekintésre).

Kisebb technikai magyarázat (nem szükséges a használathoz)
- A szolgáltatás képes kicsinyíteni a képet anélkül, hogy torzítaná (arányokat megtartva), vagy középen kivágni a pontos méret eléréséhez (cover-fit).
- A méretezés csak bizonyos képtípusokra működik (JPEG, PNG, WebP). Más formátumok (pl. SVG, animált GIF) nem skálázhatók itt.

További segítség
- Ha elakadsz, másold ki a használt URL-t és küldd el a szolgáltatás üzemeltetőjének. Írd meg, hogy melyik URL-t használtad és milyen hibaüzenetet kaptál.


