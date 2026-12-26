"""Szenen fuer Thadeos Welt. Die erste Szene einer Stadt beginnt als echtes Foto, die weiteren sind gleich gezeichnet.
mitte = Blickpunkt (x,y von oben links, 0 bis 1). wasser = Flaechen, die sich leicht bewegen."""
F='assets/reisefotos/'
def s(id,datei,titel,text,mitte,**k): return dict(id=id,datei=F+datei,titel=titel,text=text,mitte=mitte,**k)
WELT=[
dict(id='genua',name='Genua',szenen=[
 s('genua-1','genua-piratenschiff-mit-dir.jpg','An Bord','Mama und Thadeo auf dem großen Piratenschiff im Hafen von Genua.',(.5,.62),foto=1),
 s('genua-2','genua-piratenschiff-entdecken.jpg','Hinaus aufs Deck','Tür auf! Dahinter warten Masten, Seile und Kanonen.',(.5,.42),himmel=0),
 s('genua-3','genua-bustour-bobo-angeschnallt.jpg','Bobo fährt mit','Im roten Bus wird zuerst Bobo angeschnallt.',(.55,.5),himmel=0)]),
dict(id='pisa',name='Pisa',szenen=[s('pisa-1','pisa-mit-dir.jpg','Da steht er, ganz schief','Mama und Thadeo vor dem Schiefen Turm.',(.5,.36),foto=1)]),
dict(id='paris',name='Paris',szenen=[
 s('paris-4','paris-louvre.jpg','Pause am Louvre','Mama und Thadeo machen Pause vor der gläsernen Pyramide.',(.5,.5),foto=1),
 s('paris-1','paris-montmartre.jpg','Kopf an Kopf','Oben auf dem Montmartre, vor Sacré-Cœur.',(.52,.45)),
 s('paris-2','paris-eiffelturm.jpg','Zwei Eiffeltürme','Einer ist riesig, der andere passt in Thadeos Hände.',(.5,.36),himmel=0,schwarz=.17),
 s('paris-3','versailles-mit-dir.jpg','Ausflug nach Versailles','Vor dem Schloss ist so viel Platz, dass man rennen könnte.',(.45,.5))]),
dict(id='rom',name='Rom',szenen=[
 s('rom-2','rom-kolosseum-mit-dir.jpg','Mitten in der Sonne','Mama und Thadeo im Kolosseum, die Sonne genau im Rücken.',(.5,.5),foto=1,himmel=0),
 s('rom-1','rom-kolosseum.jpg','Bogen über Bogen','Das Kolosseum ist fast zweitausend Jahre alt, und es steht noch.',(.5,.5),himmel=0)]),
dict(id='venedig',name='Venedig',szenen=[
 s('venedig-1','venedig-canal-grande.jpg','Eine Straße aus Wasser','Der Canal Grande. Hier fahren Boote statt Autos.',(.5,.5),foto=1,wasser=[[(0,.68),(.3,.62),(.6,.59),(.56,.76),(.5,1),(0,1)]]),
 s('venedig-2','venedig-gondeln.jpg','Einsteigen, bitte','Die Gondeln sind schmal, lang und ein bisschen wackelig.',(.45,.5),himmel=0),
 s('venedig-3','venedig-eis','Ein Eis am Kanal','Thadeo mit Hut, Eis und Bobo im Arm.',(.4,.5),ort='venedig',himmel=0,wasser=[[(.5,.42),(.72,.42),(1,.68),(1,1),(.86,1),(.52,.5)]])]),
dict(id='florenz',name='Florenz',szenen=[s('florenz-1','florenz-schmucktisch.jpg','Ein Tisch voller Schätze','Hier entsteht Schmuck, Stück für Stück, mit der Hand.',(.6,.45),foto=1,himmel=0)]),
dict(id='danzig',name='Danzig',szenen=[
 s('danzig-1','gdansk-am-wasser.jpg','Kapitän Thadeo','Am großen Steuerrad, mitten in Danzig.',(.45,.5),foto=1),
 s('danzig-2','hamburg-am-hafen.jpg','Ein Blick hinüber','Am anderen Ufer liegt das Museumsschiff Sołdek.',(.45,.45),wasser=[[(.52,.5),(1,.5),(1,.72),(.7,.62),(.52,.6)]])]),
dict(id='sylt',name='Sylt',szenen=[
 s('sylt-1','sylt-mit-dir.jpg','Mützen fest!','Mama und Thadeo im Nordseewind.',(.55,.55),foto=1),
 s('sylt-2','sylt-aquarium.jpg','Auge in Auge','Die Schildkröte schwimmt ganz nah heran.',(.55,.45),himmel=0)]),
dict(id='salzburg',name='Salzburg',szenen=[
 s('salzburg-1','salzburg-winter.jpg','Quatsch im Winter','Mama und Thadeo in Salzburg, dick eingepackt.',(.5,.5),foto=1),
 s('salzburg-2','salzburg-hellbrunn.jpg','Bei den Fabelwesen','Im Garten von Hellbrunn wacht ein steinernes Tier.',(.55,.45),himmel=0)]),
dict(id='krakau',name='Krakau',szenen=[s('krakau-1','krakau-mit-dir.jpg','Einmal zwinkern','Mama und Thadeo auf dem großen Marktplatz in Krakau. Hinter ihnen stehen die Tuchhallen.',(.44,.4),foto=1)]),
]
