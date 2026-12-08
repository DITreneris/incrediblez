"""Where RAT RACE files live, whatever the working directory: sources/ (the Gemini stills, local),
data/ (stored inputs; the small hand-made ones are tracked) and build/ (everything made, local)."""
import os
FILM=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def data(name): return os.path.join(FILM,'data',name)
def build(name=''):
    p=os.path.join(FILM,'build',name); os.makedirs(os.path.dirname(p) if name else p,exist_ok=True); return p
