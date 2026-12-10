"""Synthetic audit of actual UI palette/button paints; no addon state changes.
Run directly to print measurements. Ratios are evidence, not a WCAG certification.
"""
from readability_fixture import client

def luminance(rgb):
    def linear(c):
        if not 0 <= c <= 1:
            raise ValueError('RGB channel outside [0,1]')
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((.2126, .7152, .0722), rgb))

def ratio(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return (y+.05)/(x+.05)

def capture():
    c=client()
    c.ex("""
local mt=getmetatable(UIParent)
mt.SetTextColor=function(self,r,g,b,a) self.auditRGB={r,g,b}; self.auditAlpha=a or 1 end
mt.SetColorTexture=function(self,r,g,b,a) self.auditRGB={r,g,b}; self.auditAlpha=a or 1 end
button=__ns.InterfaceButton(UIParent,'Recorded state',100,22)
paints={}
function snapshot(name)
 paints[name]={text=button.text.auditRGB,bg=button.bg.auditRGB,edge=button.edges[1].auditRGB,
   label=button:GetText(),marked=button.mark:IsShown()}
end
snapshot('normal')
button:GetScript('OnEnter')(button);snapshot('hover')
button:GetScript('OnLeave')(button);button:SetOn(true);snapshot('selected')
button:GetScript('OnEnter')(button);snapshot('selected hover')
button:SetOn(false);button.style='accent';button:GetScript('OnLeave')(button);snapshot('accent')
button:GetScript('OnDisable')(button);snapshot('disabled')
""")
    def rgb(t): return tuple(t[i] for i in range(1,4))
    rows=[]
    for name in ('normal','hover','selected','selected hover','accent','disabled'):
        p=c.rt.globals().paints[name]
        rows.append(dict(surface=name,text=ratio(rgb(p['text']),rgb(p['bg'])),
                         boundary=ratio(rgb(p['edge']),rgb(p['bg'])),
                         label=p['label'],marked=p['marked']))
    palette=c.ev('__ns.InterfaceColors')
    for fg,bg in [('text','bg'),('muted','panel2'),('gold','goldBg'),('green','greenBg'),('red','redBg'),('line','input')]:
        rows.append(dict(surface=fg+'/'+bg,text=ratio(rgb(palette[fg]),rgb(palette[bg]))))
    return c,rows

if __name__=='__main__':
    _,rows=capture()
    for row in rows:
        print(row)
