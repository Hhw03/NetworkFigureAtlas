"""Final typesetting for a specific export. No values, tick ranges or positions change."""
def finish(fig, family):
    from matplotlib.text import Text
    from matplotlib import font_manager
    font = {"letter": "STIXGeneral", "physics": "STIXGeneral",
            "benchmark": "Liberation Sans", "evidence": "Liberation Sans"}.get(family)
    if font:
        try:font_manager.findfont(font,fallback_to_default=False)
        except ValueError:font="DejaVu Sans"
        for t in fig.findobj(Text):
            if not t.get_text():continue
            t.set_fontfamily(font)
            t.set_math_fontfamily("stix" if family in ("letter","physics") else "dejavusans")
    for a in fig.axes:
        if not a.axison or a.name!="rectilinear" or a.get_label()=="<colorbar>":continue
        if family in ("letter","physics") and all(a.spines[s].get_visible() for s in ("bottom","left")):
            a.spines[:].set_visible(True)
            a.spines[:].set_linewidth(.75)
            a.tick_params(which="both",top=True,right=True,direction="in",pad=4.5)
        elif family in ("benchmark","evidence"):
            a.tick_params(which="major",direction="out",width=.75)
    return fig
