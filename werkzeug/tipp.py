"""Alles zum Antippen in der Kinderwelt. Bei jedem Antippen kommt der naechste Text dran, nie zweimal hintereinander derselbe.
Aufbau: Stadt -> Dinge -> (Kuerzel, Name, Ziel, [Texte], Fahrt)
  Ziel   ('haus', Mitte[, Versatz])            ein Gebaeude im Stadtmodell (Mitte = x im Modell, siehe werkzeug/blender/orte.py)
         ('ding', Modell, x, z, Groesse, Drehung)  ein eigenes Modell vor den Haeusern
         ('ort', x, z, Hoehe, Breite)          eine Stelle in der Landschaft
         ('schiff',)                           das Boot der Stadt
  Texte  'T: ... | M: ...'   T = Thadeo, M = Mama, B = Bobo. Mit | antwortet der Naechste.
Nur Dinge, die stimmen, und keine erfundenen Erlebnisse der Familie. Aufnahmen heissen assets/stimmen/{stadt}-{kuerzel}-{nummer}.mp3 (siehe SPRECHTEXTE.md)."""
TIPP=dict(
sylt=[
('leuchtturm','Der Leuchtturm',('haus',-1.5),[
 'T: Warum leuchtet der Turm eigentlich? | M: Damit Schiffe nachts wissen, wo das Land ist. Jeder Leuchtturm blinkt ein bisschen anders. So erkennt man ihn sogar im Dunkeln.',
 'M: Dieser Turm steht in Kampen. Er ist weiß mit einem breiten schwarzen Band und ungefähr vierzig Meter hoch.',
 'B: Früher musste ein Wärter die vielen Stufen hinaufsteigen und auf das Licht aufpassen. Heute geht das ganz von allein. Ein Schalter wird nie müde. Ich schon.']),
('reetdach','Das Reetdachhaus',('haus',1.2),[
 'T: Hat das Haus Haare auf dem Kopf? | M: Fast! Das ist Reet, getrocknetes Schilf. Es hält den Regen ab und das Haus schön warm.',
 'M: Damit der Wind das Dach nicht packt, wird das Schilf ganz fest verschnürt. Ein gutes Reetdach hält viele Jahrzehnte.',
 'B: Viele alte Häuser zeigen dem Wind nur ihre schmale Seite. Schlau! Ich drehe dem Wind immer den Rücken zu.']),
('strandkorb','Der Strandkorb',('ding','strandkorb',2.85,-.55,.72,-.45),[
 'M: Im Strandkorb sitzt man vor dem Wind geschützt und schaut aufs Meer. Erfunden hat ihn vor über hundert Jahren ein Korbmacher in Rostock.',
 'T: Kann man darin auch schlafen? | M: Für ein Nickerchen ist er perfekt. Die Lehne lässt sich nach hinten klappen.',
 'B: In einen Strandkorb passen genau drei: eine Mama, ein Thadeo und ein Bär.']),
('duene','Die Dünen',('ort',-3.6,-4.6,1.2,2.4),[
 'M: Jeden Winter holt sich das Meer ein Stück Strand. Darum bringen Schiffe neuen Sand nach Sylt. So bleibt die Insel groß genug.',
 'T: Wer wohnt in den Dünen? | M: Kaninchen zum Beispiel. Und Vögel, die ihre Nester im hohen Gras verstecken.',
 'B: Nach Sylt fährt sogar ein Zug. Er rollt über einen langen Damm, und links und rechts ist nur Meer.'])],
hamburg=[
('elbphilharmonie','Die Elbphilharmonie',('haus',0),[
 'T: Ist das ein Schiff oder ein Haus? | M: Ein Haus voller Musik! Unten ist die Elbphilharmonie ein alter Speicher. Oben sieht sie aus wie eine Welle aus Glas.',
 'M: In das Haus fährt eine Rolltreppe, die einen Bogen macht. Sie ist über achtzig Meter lang. Am Anfang sieht man nicht, wo sie aufhört.',
 'B: Im großen Saal sind die Wände voller kleiner Mulden. Die verteilen die Töne, damit jeder gut hört. Genau richtig für meine runden Ohren.']),
('speicher','Die Speicherstadt',('haus',3.05),[
 'M: Die Speicherstadt steht auf tausenden Holzpfählen, weil der Boden hier so weich ist.',
 'T: Wie kamen die schweren Säcke nach oben? | M: Mit Seilen. Ganz oben an den Häusern sind Winden. Damit zog man alles direkt vom Boot hinauf.',
 'M: In einem der Speicher gibt es eine winzige Welt. Dort fährt die größte Modelleisenbahn der Erde.',
 'B: Hier ist Wasser, wo sonst eine Straße ist. Bei Ebbe wird es für die Boote manchmal zu flach. Dann heißt es warten.']),
('michel','Der Michel',('haus',-2.2),[
 'M: Der grüne Turm gehört zur Kirche Sankt Michaelis. Alle in Hamburg sagen einfach Michel.',
 'T: Wer spielt da oben Trompete? | M: Der Türmer. Er bläst seine Melodie in alle vier Himmelsrichtungen, damit jeder etwas davon hat.',
 'B: Der große Zeiger der Turmuhr ist fast fünf Meter lang. So eine Uhr passt leider nicht an meine Tatze.']),
('kraene','Die Hafenkräne',('haus',3,-.15),[
 'M: Die riesigen Kräne heben Container aus den Schiffen. In so eine Kiste passt fast alles: Bananen, Fahrräder oder Teddys.',
 'T: Wo kommen die ganzen Schiffe her? | M: Aus der ganzen Welt. Manche waren viele Wochen unterwegs, bevor sie die Elbe hinauffahren.',
 'B: Die größten Containerschiffe sind so lang wie vier Fußballfelder. Ich bin so lang wie zwei Fußbälle.']),
('schiff','Die Barkasse',('schiff',),[
 'M: Dieses kleine Schiff heißt Barkasse. Es passt sogar unter den niedrigen Brücken der Speicherstadt hindurch.',
 'T: Wohin kann man hier mit dem Schiff fahren? | M: Durch den großen Hafen, durch die Speicherstadt oder mit der Hafenfähre bis zum Strand in Övelgönne.',
 'B: Vorne am Schiff ist der Bug, hinten ist das Heck. Rechts heißt Steuerbord, links heißt Backbord. Und in der Mitte, da bin ich.'])],
danzig=[
('krantor','Das Krantor',('haus',0),[
 'T: Warum hat der Kran keinen Motor? | M: Als er gebaut wurde, gab es noch gar keine Motoren. Das ist fast sechshundert Jahre her.',
 'M: Mit dem Krantor hob man Fässer und Säcke. Und man stellte damit sogar die riesigen Masten auf die Schiffe.',
 'B: Das Krantor war Kran und Stadttor zugleich. Unten gingen die Leute hindurch, und oben liefen andere im Rad.',
 'M: Im Krieg ist das Krantor abgebrannt. Die Menschen haben es wieder aufgebaut. Heute ist es ein Museum.']),
('marienkirche','Die Marienkirche',('haus',-3.3,-.05),[
 'M: Das ist die Marienkirche. Sie gehört zu den größten Kirchen der Welt, die ganz aus Backstein gebaut sind.',
 'T: Kann man da hinauf? | M: Ja, über mehr als vierhundert Stufen. Oben schaut man über alle Dächer.',
 'M: In der Kirche steht eine Uhr, so hoch wie ein Haus. Sie ist über fünfhundert Jahre alt und zeigt sogar, wie der Mond gerade aussieht.',
 'B: In der großen Uhr wohnen kleine Figuren aus Holz. Sie haben ganz oben ihr eigenes Theater.']),
('rathaus','Das alte Rathaus',('haus',1.75),[
 'M: Der schlanke Turm mit der grünen Spitze gehört zum alten Rathaus. Er ist über achtzig Meter hoch.',
 'T: Wer steht da ganz oben auf der Spitze? | M: Ein goldener König. Er heißt Sigismund August und passt auf die Stadt auf.',
 'B: Oben im Turm hängen viele Glocken. Zusammen können sie richtige Lieder spielen. Ich brumme dann mit.']),
('gefaengnis','Das alte Gefängnis',('haus',3.3),[
 'M: Das ist der Stockturm. Über zweihundert Jahre lang war er das Gefängnis der Stadt.',
 'T: Ist da mal jemand ausgebrochen? | M: Davon weiß man nichts. Die Mauern waren dick und die Fenster winzig klein.',
 'M: Zuerst war der Turm ein Stadttor. Wer nach Danzig hineinwollte, musste hier an den Wachen vorbei.',
 'M: Das kleine Haus davor heißt Peinkammer. Pein ist ein altes Wort für Schmerz. Früher hat man Gefangene dort schlimm behandelt. Zum Glück ist das heute verboten.',
 'B: Später zog etwas Schönes ein, nämlich ein Museum voller Bernstein. Heute wohnt der Bernstein in der Großen Mühle.']),
('haeuser','Die bunten Häuser',('haus',-1.9),[
 'T: Warum sind die Häuser so schmal? | M: Weil jeder gern an der Straße wohnen wollte, und dort war wenig Platz. Also baute man schmal, hoch und weit nach hinten.',
 'M: Die Häuser sehen uralt aus. Im Krieg gingen fast alle kaputt. Danach hat man sie nach alten Bildern und Plänen wieder aufgebaut.',
 'B: In Danzig wurde Herr Fahrenheit geboren. Er baute Thermometer. In Amerika misst man das Wetter heute noch nach ihm.',
 'M: Hier lebte auch Johannes Hevelius. Er schaute vom Dach aus durch riesige Fernrohre und zeichnete eine Karte vom Mond.',
 'M: In einer Gasse läuft das Regenwasser aus steinernen Tiermäulern auf die Straße. Wer genau hinschaut, entdeckt lauter Ungeheuer.']),
('neptun','Der Neptunbrunnen',('ding','neptun',-2.7,-1.0,.62,.35),[
 'T: Wer ist der Mann mit der Gabel? | M: Das ist Neptun, der König der Meere. Und die Gabel heißt Dreizack.',
 'M: Der Neptunbrunnen steht seit fast vierhundert Jahren mitten in der Stadt, auf dem Langen Markt.',
 'B: Die Sage erzählt: Leute warfen Goldmünzen in den Brunnen. Da schlug Neptun mit dem Dreizack ins Wasser, und aus den Münzen wurden lauter kleine Goldblättchen.']),
('schiff','Das Ausflugsschiff',('schiff',),[
 'M: Von Danzig aus kann man mit dem Schiff fahren: zur Westerplatte, wo der Fluss ins Meer fließt, oder weit hinaus bis nach Hel. Wollt ihr einsteigen?',
 'T: Fahren hier auch Piraten? | M: Fast. Zwei große Holzschiffe sehen aus wie Piratenschiffe. Eins heißt Löwe, das andere Schwarze Perle. Sie fahren zur Westerplatte.',
 'M: Im Sommer fahren Schiffe über die ganze Danziger Bucht. Man kommt zum Beispiel nach Sopot, zu der langen Brücke aus Holz, und weiter nach Hel.',
 'B: Bis nach Hel braucht ein gemütliches Schiff mehr als zwei Stunden. Genug Zeit für ein Nickerchen und drei Brote.'],'hel')],
krakau=[
('marienkirche','Die Marienkirche',('haus',-1.2,-.62),[
 'M: Die beiden Türme sind verschieden hoch. Die Sage erzählt von zwei Brüdern, die um die Wette gebaut haben.',
 'T: Wer spielt da oben die Trompete? | M: Feuerwehrleute! Sie wechseln sich ab und spielen jede Stunde, sogar mitten in der Nacht.',
 'M: Der große Altar in der Kirche ist aus Holz geschnitzt. Der Künstler Veit Stoß hat zwölf Jahre daran gearbeitet.',
 'B: Drinnen ist die Decke blau und voller goldener Sterne. Da möchte ich mich auf den Rücken legen und einschlafen.']),
('tuchhallen','Die Tuchhallen',('haus',1.75),[
 'M: Das lange Haus sind die Tuchhallen. Schon vor vielen hundert Jahren verkauften Händler hier Stoffe.',
 'T: Was gibt es da heute? | M: Viele kleine Stände mit Holzspielzeug, Schmuck und Bernstein. Und oben ist ein Museum voller Bilder.',
 'B: Unter dem Platz gibt es ein Museum. Dort läuft man an uralten Wegen und Mauern vorbei. Und es regnet nie.',
 'M: Der Platz vor den Tuchhallen ist einer der größten alten Marktplätze in ganz Europa.']),
('rathausturm','Der Rathausturm',('haus',4),[
 'M: Vom alten Rathaus ist nur dieser Turm übrig. Den Rest hat man vor rund zweihundert Jahren abgerissen.',
 'T: Steht der Turm schief? | M: Ein kleines bisschen. Ein großer Sturm hat ihn vor langer Zeit ein Stück zur Seite gedrückt.',
 'B: Am Eingang passen zwei Löwen aus Stein auf. Ich habe höflich gebrummt. Sicher ist sicher.']),
('drache','Der Wawel-Drache',('ding','drache',-3.15,-.95,.8,.5),[
 'T: Spuckt der wirklich Feuer? | M: Ja, der echte Drache aus Metall spuckt alle paar Minuten eine Flamme. Er steht unten am Fluss, vor seiner Höhle.',
 'M: Die Drachenhöhle unter der Burg gibt es wirklich. Man steigt über eine lange Wendeltreppe hinunter.',
 'B: An der Kirche auf dem Burgberg hängen riesige alte Knochen. Früher glaubten die Leute, die sind vom Drachen. Wahrscheinlich gehörten sie einem Mammut und einem Wal.'])],
salzburg=[
('festung','Die Festung',('haus',.35),[
 'T: Wie kommt man da hoch? | M: Zu Fuß oder mit der Festungsbahn. Die fährt schon seit mehr als hundertdreißig Jahren den Berg hinauf.',
 'M: Kein Feind hat die Festung Hohensalzburg jemals im Kampf erobert. Dafür liegt sie viel zu gut da oben.',
 'B: In der Festung gibt es eine uralte Orgel, die laut brüllt. Sie heißt Salzburger Stier. Ich habe mir vorsichtshalber die Ohren zugehalten.']),
('dom','Der Dom',('haus',-1.5),[
 'M: Im Salzburger Dom wurde Mozart getauft. Das Taufbecken steht auf vier Löwen aus Bronze.',
 'T: Was sind das für Zahlen an den Toren? | M: 774, 1628 und 1959. In diesen Jahren wurde der Dom eingeweiht, jedes Mal nach einem großen Umbau.',
 'B: Im Dom gibt es nicht nur eine Orgel, sondern sieben. Wenn sie losspielen, kitzelt es im Bauch.']),
('gassen','Die Getreidegasse',('haus',2.95),[
 'M: In der Getreidegasse hängen Schilder aus Eisen über den Läden. Früher konnten viele Leute nicht lesen. Am Bild sahen sie, was es dort zu kaufen gab.',
 'T: Hat Mozart wirklich hier gewohnt? | M: Ja, er wurde 1756 in der Getreidegasse geboren. Sein Geburtshaus ist gelb und heute ein Museum.',
 'B: Zwischen den Häusern gibt es Durchgänge zu versteckten Höfen. Das beste Versteckspiel der Welt!']),
('kugel','Die goldene Kugel',('ding','sphaera',-3.0,-.75,.72,.2),[
 'T: Warum steht da ein Mann auf einer goldenen Kugel? | M: Das hat sich der Künstler Stephan Balkenhol ausgedacht. Was der Mann da oben denkt, darf sich jeder selbst überlegen.',
 'M: Das echte Kunstwerk ist ungefähr neun Meter hoch, so hoch wie ein Haus. Bei uns ist es zum Glück ein bisschen kleiner.',
 'M: Zu dem Mann auf der Kugel gehört auch eine Frau. Sie steht nicht weit weg, versteckt in einer Nische im Felsen.',
 'B: Auf einer Kugel zu stehen ist schwer. Ich habe es mit einem Ball probiert. Einmal. Dann lag ich auf dem Rücken.']),
('schach','Das große Schachspiel',('ding','schachbrett',2.45,-.35,.92,-.3),[
 'M: Neben der goldenen Kugel ist ein riesiges Schachfeld auf den Boden gemalt. Die Figuren sind so groß, dass man sie mit beiden Armen tragen muss.',
 'M: Schaut, der Bauer! Er geht immer nur einen Schritt nach vorn. Nur beim ersten Mal darf er zwei.',
 'T: Warum darf das Pferd hüpfen? | M: Das ist der Springer. Er geht zwei Felder geradeaus und eins zur Seite. Und er darf über alle anderen drüber.',
 'M: Der Turm fährt immer geradeaus, so weit er will. Nur wenn etwas im Weg steht, muss er anhalten.',
 'B: Der König geht nur einen kleinen Schritt, aber in jede Richtung. Kann er nicht mehr weg, ist das Spiel aus. Das heißt schachmatt.'])],
venedig=[
('gondel','Die Gondel',('schiff',),[
 'M: Mit der Gondel kommt man durch ganz schmale Kanäle, in die kein anderes Boot passt. Wollt ihr einsteigen?',
 'T: Warum sind alle Gondeln schwarz? | M: Früher wollten reiche Leute immer die schönste und bunteste Gondel haben. Da hat die Stadt entschieden: Alle werden schwarz.',
 'M: Eine Gondel besteht aus 280 Teilen und aus acht verschiedenen Sorten Holz.',
 'B: Vorne glänzt ein Eisen mit sechs Zacken. Sie stehen für die sechs Stadtteile von Venedig. Ich habe zweimal nachgezählt.'],'gondel'),
('rialto','Die Rialtobrücke',('haus',1.05),[
 'M: Die Rialtobrücke ist über vierhundert Jahre alt. Lange Zeit war sie die einzige Brücke über den großen Kanal.',
 'T: Da oben sind ja Häuschen! | M: Das sind kleine Läden. Auf dieser Brücke kann man sogar einkaufen.',
 'B: In Venedig gibt es mehr als vierhundert Brücken. Ich habe bei sieben aufgehört. Weiter kann ich nicht zählen.']),
('campanile','Der Campanile',('haus',-1),[
 'M: Der hohe Turm steht am Markusplatz. Er heißt Campanile und ist fast hundert Meter hoch.',
 'M: Im Jahr 1902 ist der alte Turm eingestürzt. Kein Mensch wurde verletzt. Zehn Jahre später stand er wieder da, genau wie vorher.',
 'B: Ganz oben dreht sich ein goldener Engel im Wind. So weiß jeder, woher der Wind kommt.']),
('palazzi','Die Paläste',('haus',2.75),[
 'T: Wo ist denn hier die Haustür? | M: Viele Häuser haben zwei: eine zur Gasse und eine zum Wasser. Dort steigt man direkt ins Boot.',
 'M: Manchmal steigt das Meer so hoch, dass die Leute in Gummistiefeln über den Markusplatz laufen. Das nennt man Acqua alta, hohes Wasser.',
 'B: Venedig liegt auf mehr als hundert kleinen Inseln. Wie ein Puzzle im Meer!',
 'M: An den bunt gestreiften Pfählen macht man die Boote fest. Früher hatte jede reiche Familie ihre eigenen Farben.'])],
florenz=[
('kuppel','Die große Kuppel',('haus',0),[
 'M: In der Kuppel stecken ungefähr vier Millionen Ziegelsteine. Der Baumeister hieß Filippo Brunelleschi.',
 'T: Was ist das für eine Kugel ganz oben? | M: Sie ist vergoldet. Vor langer Zeit schlug ein Blitz ein, und die Kugel fiel herunter. Wo sie gelandet ist, liegt heute eine runde weiße Platte.',
 'B: Innen ist die Kuppel bis ganz oben bemalt. Wer alles sehen will, muss den Kopf weit in den Nacken legen. Noch weiter. Plumps!']),
('glockenturm','Der Glockenturm',('haus',-2.35),[
 'M: Den Glockenturm hat der Maler Giotto geplant. Ein Maler, der Türme baut!',
 'T: Ist der Turm angemalt? | M: Nein. Weiß, Grün und Rosa sind echte Steine. Das ist Marmor.',
 'B: Nach oben führen 414 Stufen. Einen Aufzug gibt es nicht. Ich warte gern unten.']),
('palazzo','Der Palazzo Vecchio',('haus',4.25),[
 'M: Dieser Palast ist über siebenhundert Jahre alt. Und noch heute hat hier die Stadt ihr Rathaus.',
 'T: Wer ist der große weiße Mann vor der Tür? | M: Das ist David. Michelangelo hat ihn aus einem einzigen Marmorblock gehauen. Vor dem Palast steht eine Kopie, der echte wohnt im Museum.',
 'B: Im Palast gibt es geheime Gänge hinter den Wänden. Psst. Von mir habt ihr das nicht.']),
('haeuser','Die Häuser von Florenz',('haus',-4.3),[
 'M: Ganz in der Nähe wurde Leonardo da Vinci geboren. Er malte, erfand Maschinen und schrieb seine Notizen in Spiegelschrift.',
 'T: Wozu sind die Klappläden an den Fenstern? | M: Sie halten die Sonne draußen. Im Sommer wird es hier richtig heiß.',
 'B: In Florenz erzählt man, dass hier das cremige Speiseeis erfunden wurde. Dafür gibt es von mir einen dicken Brumm.'])],
rom=[
('kolosseum','Das Kolosseum',('haus',0),[
 'M: Ins Kolosseum passten ungefähr fünfzigtausend Menschen. So viele wie in ein großes Fußballstadion.',
 'T: Wie kamen so viele Leute da hinein? | M: Durch achtzig Eingänge. Über den Bögen standen Zahlen, genau wie heute im Stadion.',
 'M: Unter dem Boden gab es Gänge und Aufzüge. So kamen Tiere und Bühnenbilder plötzlich nach oben.',
 'B: Das Kolosseum ist fast zweitausend Jahre alt. Die vielen Löcher sind entstanden, als man das Metall aus den Steinen geholt hat.']),
('petersdom','Der Petersdom',('haus',-.25),[
 'M: Die große Kuppel gehört zum Petersdom. Er ist eine der größten Kirchen der Welt.',
 'T: Ist das da hinten noch Rom? | M: Nein, dort ist der Vatikan. Das ist das kleinste Land der Welt.',
 'B: Im Vatikan steht die Schweizergarde Wache. Ihre Uniform hat Streifen in Blau, Rot und Gelb, wie ein Bonbon.']),
('bogen','Der Triumphbogen',('haus',-4.1),[
 'M: Das ist ein Triumphbogen. Damit feierten die Römer ihre Kaiser, wenn sie gewonnen hatten.',
 'T: Wozu braucht man ein Tor ohne Mauer? | M: Zum Durchmarschieren und zum Staunen. Jeder sollte sehen, wie wichtig der Kaiser war.',
 'B: Die alten Römer sprachen Latein. Ave heißt: Sei gegrüßt! Also, Ave, ihr Lieben!']),
('saeulen','Die Tempelsäulen',('haus',4.1),[
 'M: Diese Säulen gehörten zu einem Tempel. Auf dem Forum trafen sich die Römer zum Einkaufen, Reden und Beten.',
 'T: Womit haben die Römer gerechnet? | M: Mit Buchstaben! Ein I ist eins, ein V ist fünf und ein X ist zehn.',
 'M: Die Römer bauten so gute Straßen, dass man auf manchen heute noch laufen kann. Darum sagt man: Alle Wege führen nach Rom.',
 'B: Wer eine Münze in den Trevi-Brunnen wirft, kommt nach Rom zurück, sagt man. Das Geld wird eingesammelt und hilft armen Menschen.'])],
pisa=[
('turm','Der Schiefe Turm',('haus',0),[
 'T: Ist der Turm auch ein bisschen krumm? | M: Ja! Beim Weiterbauen wollte man ihn wieder gerade machen. Darum hat er einen leichten Knick, fast wie eine Banane.',
 'M: Oben im Turm hängen sieben Glocken, für jeden Ton eine.',
 'M: Es hat fast zweihundert Jahre gedauert, bis der Turm fertig war. Zwischendurch wurde lange gar nicht gebaut.',
 'B: Hinauf geht es über mehr als zweihundertfünfzig Stufen. Und bei jeder merkt man, dass alles schief ist. Huiii!']),
('dom','Der Dom',('haus',-3.6),[
 'M: Dieser Platz heißt Platz der Wunder. Dom, Taufkirche und Turm stehen hier mitten auf einer grünen Wiese.',
 'T: Gehört der Schiefe Turm zur Kirche? | M: Ja, er ist ihr Glockenturm.',
 'B: In Pisa wurde Galileo Galilei geboren. Man erzählt, er hat im Dom einer Lampe beim Schaukeln zugesehen und entdeckt: Jeder Schwung dauert gleich lang.']),
('taufkirche','Die Taufkirche',('haus',3.7),[
 'M: In dem runden Haus wurden die Kinder getauft. Es ist die größte Taufkirche in Italien.',
 'T: Warum klingt es da drin so komisch? | M: Weil der runde Raum jeden Ton lange festhält. Singt nur einer, hört es sich an wie ein ganzer Chor.',
 'B: Auch dieses Haus steht ein winziges bisschen schief. In Pisa ist das wohl Mode.'])],
genua=[
('schiff','Das Piratenschiff',('schiff',),[
 'M: Dieses Schiff heißt Neptun. Es wurde für einen Piratenfilm gebaut.',
 'T: Wozu sind die vielen Klappen an der Seite? | M: Dahinter standen auf echten Schiffen die Kanonen. Sonst blieben die Klappen zu, damit kein Wasser hineinkam.',
 'B: Ganz vorne am Schiff sitzt der Meereskönig Neptun. Er bekommt immer als Erster nasse Füße.']),
('leuchtturm','Die Lanterna',('haus',-4.4),[
 'M: Der Leuchtturm von Genua heißt Lanterna. Er ist fast fünfhundert Jahre alt und siebenundsiebzig Meter hoch.',
 'T: Womit hat er früher geleuchtet? | M: Mit Feuer. Oben brannte trockenes Holz, später nahm man Öl. Heute ist es elektrisches Licht.',
 'B: Auf dem Turm ist ein rotes Kreuz auf weißem Grund. Das ist das Wappen von Genua. Mein Zeichen ist der Knopf im Ohr.']),
('haeuser','Die Häuser am Hang',('haus',2.7),[
 'M: Genua klettert einen Berg hinauf. Darum gibt es hier Aufzüge und Zahnradbahnen, mit denen man fährt wie mit dem Bus.',
 'M: Aus Genua kam Christoph Kolumbus. Er wollte mit dem Schiff nach Indien und landete in Amerika.',
 'T: Warum sind die Häuser so bunt? | M: Man erzählt, dass die Fischer so ihr eigenes Haus schon vom Boot aus erkannt haben.',
 'B: Im Hafen gibt es ein riesiges Aquarium mit Haien und Delfinen. Ich winke denen lieber durch die Scheibe.'])],
paris=[
('eiffelturm','Der Eiffelturm',('haus',0),[
 'T: Warum rostet der Turm nicht? | M: Weil er immer wieder neu gestrichen wird. Jedes Mal braucht man ungefähr sechzig Tonnen Farbe.',
 'M: Der Eiffelturm ist 330 Meter hoch. Er sollte nur zwanzig Jahre stehen bleiben. Dann brauchte man ihn als Antenne. Zum Glück!',
 'B: Zweieinhalb Millionen Nieten halten den Turm zusammen. Mich hält nur ein bisschen Faden zusammen.']),
('daecher','Die Dächer von Paris',('haus',-3.75),[
 'M: Viele Häuser in Paris sehen ähnlich aus, weil sie fast zur gleichen Zeit gebaut wurden. Der Stein ist hell, und die Dächer sind grau.',
 'T: Wer wohnt da oben unter dem Dach? | M: Früher waren dort winzige Kammern für die Dienstmädchen. Heute hat man von dort die schönste Aussicht.',
 'B: Unter den Häusern fährt die Métro. Sie hat über dreihundert Stationen. Da kann ein Bär leicht einmal falsch aussteigen.']),
('cafe','Die Straße',('haus',3.75),[
 'T: Was heißt Baguette auf Deutsch? | M: Baguette heißt Stab. Und genauso sieht das Brot auch aus.',
 'M: Mitten durch Paris fließt die Seine. Auf ihr fahren lange Ausflugsschiffe. Von denen sieht man fast alles, was berühmt ist.',
 'B: In Paris steht eine kleine Freiheitsstatue. Ihre große Schwester steht in New York. Die war ein Geschenk aus Frankreich.']),
('laterne','Die Laterne',('haus',2.35),[
 'M: Paris nennt man auch die Stadt des Lichts. Hier gab es früher als anderswo Laternen in den Straßen.',
 'B: Früher ging abends ein Laternenanzünder von Lampe zu Lampe. Bei mir geht das Licht aus, wenn ich die Augen zumache.'])])
# Fahrten: Texte an den Haltepunkten unterwegs (Orte dazu stehen in quellen/fahrt.js) und Dinge zum Antippen am Ziel
FAHRTEN=dict(
hel=dict(stadt='danzig',start='Danzig',ziel='Hel',knopf='Einsteigen und nach Hel fahren',zurueck='Zurück nach Danzig',ende='Tippt an, was funkelt',
 halte=[
 'B: Leinen los! Ich bin heute der Kapitän. Die Mütze passt wie angegossen. | M: Die großen Schiffe fahren vor allem im Sommer. Wir waren im Herbst auf Hel. In unserer Welt fahren wir einfach los, wann wir wollen.',
 'T: Was sind das für grüne Riesen? | M: Das sind Kräne der Danziger Werft. Hier wurden Schiffe gebaut. 1980 haben die Arbeiter hier gestreikt, damit die Menschen in Polen freier leben können.',
 'M: Dort steht das Denkmal auf der Westerplatte. Hier begann 1939 der Zweite Weltkrieg. Heute erinnert es alle daran, wie wichtig Frieden ist.',
 'T: Jetzt ist überall nur noch Wasser! | M: Das ist die Danziger Bucht, ein Stück von der Ostsee. Ihr Wasser ist viel weniger salzig als in anderen Meeren. | B: Die rote Boje zeigt den Schiffen den Weg. Wie eine Ampel, die schwimmen kann.',
 'M: Da drüben liegt Sopot. Die Brücke ins Meer ist über fünfhundert Meter lang und ganz aus Holz. Eine längere aus Holz gibt es in Europa nicht.',
 'B: Land in Sicht! | M: Das ist Hel, ganz am Ende einer langen, schmalen Halbinsel. Schaut euch um!'],
 dinge=[
 ('leuchtturm','Der Leuchtturm von Hel',['M: Der Leuchtturm von Hel ist über vierzig Meter hoch und hat acht Ecken.','T: Warum steht er genau hier? | M: Weil hier das Land zu Ende ist. Ohne sein Licht könnten Schiffe in der Nacht auf den Sand fahren.','B: Vor langer Zeit brannte auf dem Turm ein Feuer aus Kohle. Heute genügt eine Lampe, und keiner bekommt rußige Pfoten.']),
 ('robben','Die Robben',['M: Das sind Kegelrobben. In Hel gibt es eine Station, die kranke Robben gesund pflegt.','T: Warum liegen manche Robbenbabys ganz allein am Strand? | M: Sie haben ihre Mama im Sturm verloren. Die Helfer füttern sie. Wenn sie stark genug sind, schwimmen sie zurück ins Meer.','M: Wer am Strand eine Robbe findet, bleibt weit weg, ist leise und ruft Hilfe. Streicheln darf man sie nicht.','B: Robben können viele Minuten lang die Luft anhalten. Ich übe das jedes Mal in der Waschmaschine.']),
 ('boot','Das türkise Boot',['M: Dieses alte Holzboot fährt nicht mehr hinaus. Dafür hat ihm jemand ein neues Kleid in Türkis gemalt. So eins haben wir auf Hel wirklich gesehen.','T: Hat eine Qualle ein Gehirn? | M: Nein. Auch kein Herz und keine Knochen. Auf einem anderen Boot in Hel haben wir eine rosa Qualle entdeckt, die war gemalt.']),
 ('neptun','Neptun von Hel',['M: Als wir auf Hel waren, stand Neptun noch am Hafen. Im Herbst 2024 wurde er abgebaut. Er sollte mit dem Schiff bis nach Australien reisen.','T: Wie schwer ist so ein Neptun? | M: Über zwei Tonnen. So viel wie ein Nashorn.','B: Neptun ist der König der Meere. Der wird auf der langen Reise bestimmt nicht seekrank.']),
 ('stein','Der Stein mit dem Greif',['M: Auf dem Stein steht: Hel, Początek Polski. Das heißt: Hier fängt Polen an.','T: Was ist das für ein Tier? | M: Ein Greif. Er ist halb Adler und halb Löwe. Er ist das Wappentier der Kaschuben, die hier an der Küste zu Hause sind.','M: Die Halbinsel ist ungefähr fünfunddreißig Kilometer lang und an manchen Stellen so schmal, dass man das Meer auf beiden Seiten hat.'])]),
gondel=dict(stadt='venedig',start='Rialto',ziel='Markusplatz',knopf='Einsteigen und Gondel fahren',zurueck='Zurück an Land',ende='Tippt an, was funkelt',
 halte=[
 'B: Bitte alle hinsetzen! Ich bin heute der Gondoliere. Mein Hut ist aus Stroh, und mein Ruder ist länger als ich.',
 'T: Warum rudert Bobo nur auf einer Seite? | M: Das machen alle Gondolieri so. Das Ruder liegt in einer Gabel aus Holz, die heißt Forcola. Damit kann man fahren, bremsen und sogar rückwärts rudern.',
 'M: Achtung, wir fahren unter einer Brücke hindurch. Der Baumeister der Rialtobrücke hieß Antonio da Ponte. Da Ponte heißt übersetzt: von der Brücke!',
 'T: Wie bekommen die Leute hier ihre Pakete? | M: Mit dem Boot. Die Post, die Feuerwehr und sogar das Taxi kommen hier übers Wasser.',
 'B: An jeder Ecke ruft der Gondoliere laut Oè! Das heißt: Achtung, ich komme! Oèèè!',
 'M: Und da ist der Markusplatz. Endstation! Schaut euch in Ruhe um.'],
 dinge=[
 ('palast','Der Dogenpalast',['M: In diesem Palast wohnte der Doge. So hieß früher der Chef von Venedig.','T: Gab es hier auch ein Gefängnis? | M: Ja, gleich nebenan. Hinüber führt eine kleine Brücke. Sie heißt Seufzerbrücke, weil die Gefangenen dort noch einmal nach draußen schauten und seufzten.','B: Unten sind dünne Säulen, oben ist die schwere Mauer. Als hätte jemand das Haus verkehrt herum gebaut. Hält trotzdem!']),
 ('loewe','Der Löwe mit Flügeln',['M: Der Löwe mit den Flügeln ist das Zeichen von Venedig. Er gehört zum heiligen Markus.','B: Ein Löwe, der fliegen kann! Ich kann nur fallen. Aber das mache ich sehr weich.','T: Wie kommt der Löwe da hinauf? | M: Die Säulen kamen vor vielen hundert Jahren mit dem Schiff nach Venedig. Man erzählt, dass eine dritte dabei ins Wasser gefallen ist.']),
 ('turm','Der Campanile',['M: Von oben sieht man die ganze Stadt und das Meer. Mit dem Aufzug dauert es nicht einmal eine Minute.','T: Was haben die Glocken früher gesagt? | M: Jede hatte ihre eigene Aufgabe. Eine rief morgens zur Arbeit, eine andere sagte: Feierabend!'])]))
