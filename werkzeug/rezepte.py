"""Rezepte aus dem Camper. Beim Gurkenquark stammen Mengen und Handgriffe von den Fotos der Familie. Beim Sushi zeigt das Foto die Zutaten, die Mengen sind uebliche Werte.
Neues Rezept: einen weiteren Eintrag anhaengen. Ein Schrittbild ist ein Foto aus assets/reisefotos oder eine Zeichnung aus assets/rezept (.svg)."""
REZEPTE=[dict(id='gurkenquark',name='Thadeos Gurkenquark',unter='Mit Crackern und Tomaten',bild='rezept-fertig-nah.jpg',lage='50% 48%',
 text='Das ist Thadeos Lieblingsrezept im Camper. Man braucht keinen Herd, kein warmes Wasser und nur ein einziges Tablett.',
 menge='Für zwei bis drei hungrige Camper',zeit='15 Minuten',minuten=15,herd='Ohne Herd',titel='Das kommt aufs Tablett',
 zutaten=[('1','Salatgurke'),('400 g','griechischer Joghurt oder Quark'),('2','kleine rote Zwiebeln'),('2 bis 3','Knoblauchzehen'),('1 kleines Bund','Petersilie'),('1 Handvoll','Kirschtomaten'),('viele','Cracker'),('etwas','Salz und Pfeffer')],
 schritte=[
 ('rezept-zutaten.jpg','Alles aufs Tablett','Gurke, Joghurt, Zwiebeln, Knoblauch und Petersilie zurechtlegen. Ein Zerkleinerer zum Ziehen ist praktisch, denn er braucht keinen Strom.'),
 ('rezept-zwiebeln-knoblauch.jpg','Zuerst die Zwiebeln','Die Zwiebeln in Scheiben schneiden und mit dem geschälten Knoblauch hineingeben. Die Klingen sind scharf. Das machen die Großen.'),
 ('rezept-thadeo-zieht.jpg','Jetzt kommt Thadeo','Deckel fest zu, eine Hand obendrauf und dann ziehen, ziehen, ziehen! Drinnen wird alles klitzeklein.'),
 ('rezept-gurkenscheiben.jpg','Die Gurke hinterher','Dicke Scheiben reichen. Deckel wieder zu und noch einmal kräftig ziehen.'),
 ('rezept-klein-gehackt.jpg','Halt, das genügt','Kleine Stückchen sollen übrig bleiben, damit es beim Essen knackt. Mit Salz und Pfeffer würzen.'),
 ('rezept-joghurt-petersilie.jpg','Weiß und grün','Die Klingen herausnehmen. Joghurt und grob geschnittene Petersilie dazugeben und alles umrühren.'),
 ('rezept-fertig.jpg','Die Cracker-Krone','Cracker rundherum hineinstecken, Tomaten in die Mitte und noch etwas Petersilie darüber. Fertig!')],
 tipps=[('Lieber mild?','Dann nehmt nur eine Zwiebel und eine halbe Knoblauchzehe. Nachwürzen geht immer.'),('Mit Quark','Quark ist fester als Joghurt. Ein Schluck Milch macht ihn cremig.'),('Unterwegs','Erst kurz vor dem Essen anrühren und den Rest in den Kühlschrank stellen. Die Cracker bleiben knusprig, wenn sie ganz zum Schluss hineinkommen.')]),
dict(id='sushi',name='Sushi aus dem Camper',unter='Mit Fisch aus der Dose und Avocado',bild='rezept-sushi-belegen.jpg',lage='50% 60%',
 text='Sushi kommt aus Japan und klingt schwer. Ist es aber nicht! Man braucht einen Topf, einen Teller und Geduld beim Rollen. Roher Fisch kommt bei uns nicht hinein, deshalb klappt es auch unterwegs.',
 menge='Für zwei bis drei hungrige Camper',zeit='50 Minuten',minuten=50,herd='Ein Topf reicht',titel='Das kommt in die Rolle',
 zutaten=[('250 g','Sushireis, zur Not Milchreis'),('330 ml','Wasser'),('4','Nori-Blätter, das sind getrocknete Algen'),('1 Dose','Thunfisch, gut abgetropft'),('1','reife Avocado'),('3 Esslöffel','Reisessig oder milder Essig'),('1 Esslöffel','Zucker'),('½ Teelöffel','Salz'),('etwas','Sojasoße zum Tunken')],
 schritte=[
 ('sushi-1.svg','Der Reis macht den Anfang','Den Reis waschen, bis das Wasser fast klar bleibt. Dann mit dem frischen Wasser aufkochen, Deckel drauf und bei kleiner Hitze zwölf Minuten garen. Danach zehn Minuten stehen lassen und nicht gucken!'),
 ('sushi-2.svg','Süß, sauer, salzig','Essig, Zucker und Salz verrühren und unter den warmen Reis heben. Jetzt muss er abkühlen. Thadeo darf mit einem Teller Wind machen.'),
 ('sushi-3.svg','Das Algenblatt bekommt eine Decke','Die glänzende Seite kommt nach unten. Den Reis mit nassen Fingern flach drücken. Oben bleibt ein Streifen frei, zwei Finger breit.'),
 ('sushi-4.svg','Jetzt wird belegt','Den Fisch auf einem Teller mit der Gabel zerdrücken. Dann eine Reihe Fisch und eine Reihe Avocado auf den Reis legen. Nicht zu viel, sonst geht die Rolle nicht zu.'),
 ('sushi-5.svg','Rollen wie eine Isomatte','Unten anfangen, fest andrücken und immer weiterrollen. Den freien Streifen mit etwas Wasser bestreichen, der klebt alles zu. Ohne Matte geht es auch mit einem sauberen Geschirrtuch.'),
 ('sushi-6.svg','Schneiden dürfen die Großen','Ein scharfes Messer nass machen und die Rolle in sechs Stücke schneiden. Zwischendurch das Messer abwischen, dann bleiben die Ränder glatt.'),
 ('sushi-7.svg','Stäbchen oder Finger?','In Japan darf man Sushi auch mit den Fingern essen. Kurz in die Sojasoße tunken und dann der ganze Happs auf einmal!')],
 tipps=[('Kein Fisch da?','Gurke, Möhre, Paprika oder Omelett schmecken genauso gut in der Rolle.'),('Alles klebt?','Stellt eine Schüssel Wasser daneben und macht die Hände immer wieder nass.'),('Gleich aufessen','Im Camper ist der Kühlschrank klein. Rollt nur so viel, wie ihr heute esst, dann bleibt das Algenblatt knusprig.')])]
