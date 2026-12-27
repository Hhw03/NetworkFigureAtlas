"""Typography and axis rules for the portable CSV templates. Keep data encodings intact."""
def finish(fig, family, values=None):
    from matplotlib import font_manager as fm
    from matplotlib.text import Text
    from framework import resolve_fonts
    import re
    values=values or {}
    names=resolve_fonts()
    def numeric(s):
        q=s.strip().replace('\\mathdefault','').replace('\\times','×')
        return re.fullmatch(r'[()+0-9/−–.,eE$%{}^× -]+',q) and re.search('[0-9]',q)
    for a in fig.axes:
        # Force lazy tick creation before resolving text roles.
        a.get_xticklabels()
        a.get_yticklabels()
    for t in fig.findobj(Text):
        s=t.get_text()
        if not s or re.search(r'[\u3400-\u9fff]',s):continue
        t.set_fontfamily(names['number' if numeric(s) else 'label'])
        t.set_math_fontfamily('stix')
    width=values.get('axis_pt',.7)
    for a in fig.axes:
        if not a.axison or a.name!='rectilinear' or a.get_label()=='<colorbar>':continue
        a.spines[:].set_linewidth(width)
        a.tick_params(which='major',width=width)
        if family in ('letter','physics') and all(a.spines[s].get_visible() for s in ('bottom','left')):
            a.spines[:].set_visible(True)
            a.tick_params(which='both',top=True,right=True,direction='in',pad=4.5)
        elif family in ('benchmark','evidence'):
            a.tick_params(which='major',direction='out')
    return fig
