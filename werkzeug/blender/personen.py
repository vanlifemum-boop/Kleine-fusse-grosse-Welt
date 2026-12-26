"""Welche Person steht wo auf dem Blatt assets/animation/orte/{ort}/avatar-modellblatt.webp (Reihenfolge von links).
mund = Spalte, Zeile, halbe Breite, Neigung in der Vorderansicht, halb = dasselbe in der Halbansicht. Messgitter (python3 werkzeug/blender/blatt.py ZIELORDNER BLATT zeichnet es), kinn = Zeile.
links = Seitenansicht schaut nach links. rueck = Rucksack oder Kapuze: Zeile von, bis, Spalte der Trennung in der Seitenansicht.
achsel, breite = nur noetig, wenn die Aermel am Koerper anliegen (Zeile der Achsel, halbe Breite des Rumpfs).
schulter = nur bei Kapuze oder Pelzkragen noetig: Abstand des Schultergelenks von der Mitte und seine Zeile.
sauber = Aermel oben im Stoff faerben, falls Haare, Pelz oder der Blattrand dort stoeren. spiegel = 1 oder -1: beide Aermel nach dem Arm auf dieser Seite faerben (1 = im Blatt rechts).
hemd = Saum des Oberteils, falls das Stoffstueck nur fuer das Oberteil gilt.
haar_bis = Zeile, bis zu der hinten lange Haare haengen. muster = Stueck Stoff aus der Vorderansicht (Spalte von, bis, Zeile von, bis) fuer den Ruecken, sonst wird er einfarbig wie vorn."""
PERSONEN={
 'genua':[dict(wer='mama',mund=(210,118,17,0),halb=(180,109,14,0),kinn=140,rueck=(245,375,92),haar_bis=236),dict(wer='thadeo',mund=(231,171,20,0),halb=(214,155,17,-0.35),kinn=205,muster=(156,166,300,312),hemd=455,umlauf=.07)],
 'pisa':[dict(wer='mama',mund=(218,121,16,0),halb=(215,118,14,0),kinn=145,rueck=(235,370,100),haar_bis=232),dict(wer='thadeo',mund=(249,173,17,0),halb=(228,171,15,0),kinn=199)],
 'paris':[dict(wer='mama',mund=(235,121,16,0),halb=(177,117,14,0),kinn=145,haar_bis=285),dict(wer='thadeo',mund=(234,150,19,0),halb=(134,154,13,0),kinn=177,links=1,rueck=(205,425,204))],
 'salzburg':[dict(wer='mama',mund=(236,132,17,0),halb=(198,129,15,0),kinn=155,haar_bis=172,achsel=300,breite=72,muster=(130,190,370,440),schulter=(77,210),spiegel=1),dict(wer='thadeo',mund=(226,206,20,-0.4),halb=(158,209,22,-0.4),kinn=222,links=1,achsel=370,breite=74,rueck=(200,440,232),muster=(175,220,380,450),schulter=(88,272))],
 'rom':[dict(wer='thadeo',mund=(200,156,26,0.19),halb=(176,162,22,0.3),kinn=190),dict(wer='mama',mund=(200,133,19,0),halb=(161,127,15,0.1),kinn=156,haar_bis=165,muster=(140,215,265,370))],
 'sylt':[dict(wer='mama',mund=(191,133,18,0),halb=(161,131,15,0),kinn=160,haar_bis=300,sauber=1),dict(wer='thadeo',mund=(208,175,20,0),halb=(190,167,18,0),kinn=196,achsel=335,breite=80,schulter=(89,240))],
 'danzig':[dict(wer='thadeo',mund=(272,156,21,0),halb=(247,151,17,0),kinn=184,rueck=(165,305,82),schulter=(90,264),sauber=1)],
 'venedig':[dict(wer='thadeo',mund=(222,176,15,0),halb=(185,172,13,0),kinn=203,muster=(155,200,330,470)),dict(wer='bobo',mund=None,kinn=288,hoehe=.46)],
}
ORDNER={'danzig':'gdansk'} # Ordnername, wenn er anders heisst als die Stadt auf der Seite
