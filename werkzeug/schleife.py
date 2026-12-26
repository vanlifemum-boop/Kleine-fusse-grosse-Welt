"""Macht aus einem eigenen Video eine kurze, stumme Schleife ohne sichtbaren Schnitt, dazu das passende Standbild.
Aufruf: python3 werkzeug/schleife.py FILM.mp4 NAME VON BIS     (Sekunden)
Ergebnis: assets/lebendig/NAME.mp4 und bilder-zum-bearbeiten/NAME.jpg. Der Ton bleibt immer draussen, damit keine Stimmen veroeffentlicht werden."""
import os,subprocess,sys
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));BLENDE=.7;SEITE=640
def schleife(film,name,von,bis):
    L=bis-von;aus=f'{W}/assets/lebendig/{name}.mp4'
    form=f'fps=24,scale={SEITE}:-2:flags=lanczos,format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS'
    f=f'[0:v]trim={von+BLENDE}:{bis},{form}[a];[0:v]trim={von}:{von+BLENDE},{form}[b];[a][b]xfade=transition=fade:duration={BLENDE-.05}:offset={L-2*BLENDE}[v]'
    r=lambda *x:subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error',*x],check=True)
    r('-i',film,'-filter_complex',f,'-map','[v]','-an','-map_metadata','-1','-c:v','libx264','-preset','slow','-crf','28','-movflags','+faststart','-threads','2',aus)
    r('-ss',str(von+BLENDE),'-i',film,'-frames:v','1','-map_metadata','-1','-q:v','2',f'{W}/bilder-zum-bearbeiten/{name}.jpg')
    print(name,os.path.getsize(aus)//1024,'KB')
if __name__=='__main__': schleife(sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
