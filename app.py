
import json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Teammate Scout", layout="wide",
                   initial_sidebar_state="expanded")

INK="#0C0F14"; PANEL="#141922"; PANEL2="#1B222D"; LINE="#28313D"
TEXT="#E9EEF4"; MUTED="#8B99A9"; DIM="#5D6874"
RED="#E43B3B"; MADE="#37D39B"; GOLD="#E8C15A"; COURT="#3A4552"; HOT="#EB6834"; TEAL="#1D9E75"

st.markdown(f"""
<style>
.stApp {{ background:{INK}; }}
section[data-testid="stSidebar"] {{ background:{PANEL}; border-right:1px solid {LINE}; }}
.block-container {{ padding-top:2rem; max-width:1180px; }}
h1,h2,h3,h4,p,span,div,label {{ color:{TEXT}; }}
.kick {{ color:{RED}; text-transform:uppercase; letter-spacing:.28em; font-size:11px; font-weight:700; }}
.subtle {{ color:{MUTED}; font-size:13px; }}
.big {{ font-family:'Oswald',sans-serif; font-size:30px; font-weight:600; line-height:1; }}
.jersey {{ color:{RED}; font-family:'Oswald'; font-weight:700; font-size:30px; }}
.hd {{ text-transform:uppercase; letter-spacing:.16em; font-size:12px; color:{MUTED}; font-weight:700;
       border-left:3px solid {RED}; padding-left:9px; margin:2px 0 12px; }}
.metricbox {{ background:{PANEL}; border:1px solid {LINE}; border-radius:10px; padding:11px 8px; text-align:center; }}
.metricbox .v {{ font-family:'IBM Plex Mono',monospace; font-weight:600; font-size:19px; }}
.metricbox .l {{ text-transform:uppercase; letter-spacing:.12em; font-size:9px; color:{DIM}; margin-top:3px; }}
.leg {{ display:flex; gap:16px; flex-wrap:wrap; font-size:12px; color:{MUTED}; margin-top:-4px; }}
.card {{ background:{PANEL}; border:1px solid {LINE}; border-radius:12px; padding:16px 18px; height:100%; }}
.bignum {{ font-family:'IBM Plex Mono'; font-weight:600; font-size:34px; line-height:1; }}
.chip {{ display:inline-block; background:{PANEL2}; border:1px solid {LINE}; border-radius:20px;
         padding:3px 10px; font-size:12px; margin:3px 4px 0 0; color:{TEXT}; }}
.chip b {{ color:{GOLD}; font-family:'IBM Plex Mono'; }}
</style>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

@st.cache_data
def load():
    return pd.read_csv("data/players.csv"), pd.read_csv("data/shots.csv")
players, shots = load()
TEAM = players["team"].mode().iloc[0]

ZONES=[("rim","At the rim"),("paint","Paint (non-RA)"),("mid","Mid-range"),
       ("lc3","Left corner 3"),("rc3","Right corner 3"),("atb3","Above the break 3")]
ZKEY={"rim":"Restricted Area","paint":"In The Paint (Non-RA)","mid":"Mid-Range",
      "lc3":"Left Corner 3","rc3":"Right Corner 3","atb3":"Above the Break 3"}
ZCENTER={"rim":(140,42),"paint":(140,88),"mid":(206,96),"lc3":(256,42),"rc3":(24,42),"atb3":(140,150)}
PERIMETER=["mid","lc3","rc3","atb3"]
THREE_ZONES={"Left Corner 3","Right Corner 3","Above the Break 3"}
RIM_ZONES={"Restricted Area","In The Paint (Non-RA)"}
_rz=shots.groupby("zoneBasic").size()
ROSTER_SHARE={k:100*_rz.get(ZKEY[k],0)/len(shots) for k,_ in ZONES}
MIN_SAMPLE=25

def V(row,k):
    v=row.get(k); return None if (v is None or (isinstance(v,float) and np.isnan(v))) else v
def jload(x):
    try: return json.loads(x) if isinstance(x,str) and x.strip() and x!="{}" else {}
    except Exception: return {}
def arc(cx,cy,r,t1,t2,n=60):
    t=np.radians(np.linspace(t1,t2,n)); return cx+r*np.cos(t), cy+r*np.sin(t)
def court_traces():
    T=[]
    def ln(x,y): T.append(go.Scatter(x=x,y=y,mode="lines",line=dict(color=COURT,width=1.4),
                                     hoverinfo="skip",showlegend=False))
    ln([0,280],[0,0]); ln([0,0],[0,175]); ln([280,280],[0,175])
    ln([94.5,185.5,185.5,94.5,94.5],[0,0,108,108,0])
    fx,fy=arc(140,108,33,0,360); ln(fx,fy)
    rx,ry=arc(140,30,23,0,180); ln(rx,ry)
    bx,by=arc(140,30,7.5,0,360); ln(bx,by)
    ln([123,157],[20,20]); ln([17,17],[0,55]); ln([263,263],[0,55])
    ax,ay=arc(140,30,125.5,11.5,168.5); ln(ax,ay)
    return T
def court_fig(h=430):
    f=go.Figure(court_traces())
    f.update_layout(paper_bgcolor=PANEL2,plot_bgcolor=PANEL2,margin=dict(l=6,r=6,t=6,b=6),
        height=h,showlegend=False,
        xaxis=dict(visible=False,range=[-6,286],fixedrange=True),
        yaxis=dict(visible=False,range=[-6,178],scaleanchor="x",scaleratio=1,fixedrange=True))
    return f
def chips(d, unit=""):
    if not d: return f'<span class="subtle">—</span>'
    return "".join(f'<span class="chip">{k.split()[-1] if " " in k else k} <b>{v}{unit}</b></span>'
                   for k,v in d.items())

# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown(f'<div class="kick">{TEAM} (men) · demo</div>', unsafe_allow_html=True)
    st.markdown("### Teammate Scout")
    st.markdown('<div class="subtle">Every number is a real count from the play-by-play — '
                'no ratings, no estimates.</div>', unsafe_allow_html=True)
    st.divider()
    view=st.radio("view",["Roster overview","Player card"],label_visibility="collapsed")
    st.divider()
    # selector lists everyone, best-sampled first, so new / low-data players are reachable too
    order=players.sort_values(["shots_tracked","games","pts"],ascending=False)
    names=order["name"].tolist()
    sel=st.selectbox("Teammate", names, index=0)
    st.divider()
    st.caption(f"Demo dataset: {TEAM}'s men's team (deepest sample in the FIBA data). "
               "Shot maps use the games with play-by-play; small samples are flagged.")

TOTAL_GAMES = int(players["pbp_games"].max()) if "pbp_games" in players else 0


# ROSTER OVERVIEW — triage the whole roster, see who you have data on
def depth_label(s):
    s = 0 if (s is None or (isinstance(s,float) and np.isnan(s))) else s
    if s>=40: return "Full"
    if s>=15: return "Partial"
    if s>=1:  return "Minimal"
    return "None — unseen"

if view=="Roster overview":
    st.markdown(f'<span class="big">{TEAM} — roster overview</span>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">Who you have real data on, and who is a blank slate. '
                'On a camp roster full of new faces, this is where the gaps show.</div>',
                unsafe_allow_html=True)
    st.write("")
    rows=[]
    for _,p in players.sort_values(["shots_tracked","pts"],ascending=False).iterrows():
        st_=p.get("shots_tracked"); st_=0 if (st_ is None or (isinstance(st_,float) and np.isnan(st_))) else int(st_)
        lean="—"
        if st_>0:
            zz={l:(p.get(f"diet_{k}") or 0) for k,l in ZONES}
            top=max(zz,key=zz.get); lean=f"{top} {zz[top]:.0f}%"
        rows.append({"Player":p["name"],"Games":int(p["games"]),"Shots":st_,
                     "PTS":p.get("pts"),"AST":p.get("ast"),"REB":p.get("reb"),
                     "3P%":p.get("fg3pct"),"Shot lean":lean,"Data":depth_label(st_)})
    df=pd.DataFrame(rows)
    palette={"Full":MADE,"Partial":GOLD,"Minimal":HOT,"None — unseen":DIM}
    def color_depth(v): return f"color:{palette.get(v,TEXT)};font-weight:600;"
    styled=(df.style.map(color_depth,subset=["Data"])
              .format({"PTS":"{:.1f}","AST":"{:.1f}","REB":"{:.1f}","3P%":"{:.0f}"},na_rep="—"))
    st.dataframe(styled,hide_index=True,use_container_width=True,height=520)
    full=(df["Data"]=="Full").sum(); none=(df["Data"]=="None — unseen").sum()
    st.markdown(f'<div class="leg"><span style="color:{MADE}">● Full</span>'
                f'<span style="color:{GOLD}">● Partial</span>'
                f'<span style="color:{HOT}">● Minimal</span>'
                f'<span style="color:{DIM}">● None (unseen)</span></div>',unsafe_allow_html=True)
    st.caption(f"{full} players with a full shot sample · {none} with none. "
               "Open any player in the sidebar to see their card.")
    st.stop()

r=players[players["name"]==sel].iloc[0]
ps=shots[shots["name"]==sel]
n=len(ps); thin=n<MIN_SAMPLE

# ---------------- header ----------------
jersey=f"#{int(r['uniformNumber']):02d}" if pd.notna(r['uniformNumber']) else "—"
st.markdown(f'<span class="jersey">{jersey}</span>&nbsp;&nbsp;<span class="big">{sel}</span>',
            unsafe_allow_html=True)
flag=f'  ·  <span style="color:{HOT}">small sample ({n} tracked shots)</span>' if thin else ""
st.markdown(f'<span class="subtle">{int(r["games"])} games · {r["min"]} min · '
            f'{int(r["starter"])}% starts{flag}</span>', unsafe_allow_html=True)
mets=[("pts","PTS"),("ast","AST"),("reb","REB"),("bd_pct","ON-BALL"),("ts","TS%"),("efg","eFG%")]
cols=st.columns(len(mets))
for c,(k,l) in zip(cols,mets):
    v=V(r,k)
    disp = "—" if v is None else (f"{v:.0f}%" if k=="bd_pct" else v)
    c.markdown(f'<div class="metricbox"><div class="v">{disp}</div>'
               f'<div class="l">{l}</div></div>', unsafe_allow_html=True)
if n==0:
    st.warning("No tracked play-by-play for this player — box-score averages only. "
               "On a real camp roster, this is what a brand-new teammate looks like: "
               "you know the line, not the tendencies.")
st.write("")

# ============ 1. MAP (where they score, pocket, open floor) ============
st.markdown('<div class="hd">Where they score · their pocket</div>', unsafe_allow_html=True)
left,right=st.columns([1.05,1])
with left:
    if n==0:
        st.info("No shot-location data for this player in the sample.")
    else:
        md=ps[ps["made"]==True]
        zc={k:int((ps["zoneBasic"]==ZKEY[k]).sum()) for k,_ in ZONES}
        zshare={k:(100*zc[k]/n if n else 0) for k,_ in ZONES}
        open_zones=[] if thin else [k for k in PERIMETER
                    if zshare[k]<0.5*ROSTER_SHARE[k] and ROSTER_SHARE[k]>=4]
        fig=court_fig(455)
        for k in open_zones:
            cx,cy=ZCENTER[k]
            fig.add_trace(go.Scatter(x=[cx],y=[cy],mode="markers",
                marker=dict(size=30,color=TEAL,opacity=.16,line=dict(color=TEAL,width=1.2)),
                hovertext=f"{dict(ZONES)[k]}: {zc[k]} of {n} — open floor",hoverinfo="text",showlegend=False))
        # shot pocket ring
        px,py,patt,pmk=V(r,"px"),V(r,"py"),V(r,"patt"),V(r,"pmk")
        if px is not None and patt and patt>=4:
            cxr,cyr=arc(px,py,30,0,360)
            fig.add_trace(go.Scatter(x=cxr,y=cyr,mode="lines",line=dict(color=GOLD,width=2,dash="dot"),
                hovertext=f"shot pocket: {int(pmk)}/{int(patt)} ({100*pmk/patt:.0f}%)",hoverinfo="text",showlegend=False))
        # made shots as bubbles, misses as subtle yellow circles
        ms=ps[ps["made"]==False]
        fig.add_trace(go.Scatter(x=ms["x"],y=ms["y"],mode="markers",
            marker=dict(size=10,color="rgba(0,0,0,0)",line=dict(color="#F2C94C",width=1.8)),
            hovertext=ms["zoneBasic"]+" · miss",hoverinfo="text"))
        fig.add_trace(go.Scatter(x=md["x"],y=md["y"],mode="markers",
            marker=dict(size=13,color=MADE,opacity=.6,line=dict(color="#0C0F14",width=1)),
            hovertext=md["zoneBasic"]+" · made",hoverinfo="text"))
        legend=(f'<span>● <span style="color:{MADE}">made</span></span>'
                f'<span>○ <span style="color:#F2C94C">missed</span></span>'
                f'<span>◌ <span style="color:{GOLD}">shot pocket</span></span>')
        if open_zones:
            legend+=f'<span>▢ <span style="color:{TEAL}">open floor</span></span>'
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        st.markdown(f'<div class="leg">{legend}</div>', unsafe_allow_html=True)
        st.caption(f"{int(md.shape[0])} makes · {int(ms.shape[0])} misses · bubbles cluster where they score")

with right:
    st.markdown('<div class="hd">Where their shots come from</div>', unsafe_allow_html=True)
    if V(r,"shots_tracked") is None:
        st.info("No shot-location data in the sample.")
    else:
        labels=[l for _,l in ZONES]; share=[V(r,f"diet_{k}") or 0 for k,_ in ZONES]
        fgp=[]
        for k,_ in ZONES:
            a=V(r,f"za_{k}") or 0; m=V(r,f"zm_{k}") or 0
            fgp.append(f"{int(m)}/{int(a)} · {100*m/a:.0f}%" if a else "—")
        f2=go.Figure(go.Bar(x=share,y=labels,orientation="h",marker=dict(color=RED),
            text=[f"{s:.0f}%" for s in share],textposition="outside",textfont=dict(color=TEXT),
            customdata=fgp,hovertemplate="%{y}: %{x:.0f}% of shots<br>%{customdata}<extra></extra>"))
        f2.update_layout(paper_bgcolor=PANEL2,plot_bgcolor=PANEL2,height=300,margin=dict(l=6,r=30,t=8,b=6),
            xaxis=dict(title="% of shots",gridcolor=LINE,color=MUTED,range=[0,max(share)*1.25+5]),
            yaxis=dict(color=TEXT,autorange="reversed"))
        st.plotly_chart(f2,use_container_width=True,config={"displayModeBar":False})
        st.caption("Made / attempted · FG% on hover")
st.write("")

# ============ 2. CREATION  +  SECOND CHANCES ============
c1,c2=st.columns(2)
with c1:
    st.markdown('<div class="hd">How they create their shot</div>', unsafe_allow_html=True)
    mf=V(r,"made_fg") or 0; sf=V(r,"self_made") or 0; af=V(r,"ast_made") or 0
    if mf==0:
        st.markdown('<div class="card"><span class="subtle">No tracked makes.</span></div>',unsafe_allow_html=True)
    else:
        selfpct=100*sf/mf
        bar=go.Figure()
        bar.add_trace(go.Bar(x=[sf],y=["make"],orientation="h",marker_color=MADE,name="Self-created",
                             text=[f"{sf} self-created"],textposition="inside",insidetextanchor="middle"))
        bar.add_trace(go.Bar(x=[af],y=["make"],orientation="h",marker_color=GOLD,name="Off a pass",
                             text=[f"{af} assisted"],textposition="inside",insidetextanchor="middle"))
        bar.update_layout(barmode="stack",paper_bgcolor=PANEL,plot_bgcolor=PANEL,height=90,
            margin=dict(l=6,r=6,t=6,b=6),showlegend=False,
            xaxis=dict(visible=False),yaxis=dict(visible=False))
        st.plotly_chart(bar,use_container_width=True,config={"displayModeBar":False})
        st.markdown(f'<div style="font-size:14px;margin-top:-6px">'
                    f'<b style="color:{MADE}">{sf} of {mf}</b> makes self-created '
                    f'<span class="subtle">({selfpct:.0f}%)</span></div>',unsafe_allow_html=True)
        ab=jload(V(r,"assisted_by"))
        if ab:
            st.markdown(f'<div class="subtle" style="margin-top:8px">Set up by:</div>{chips(ab)}',
                        unsafe_allow_html=True)
        st.caption("Self-created = no assist on the make (iso / pull-off-the-dribble). "
                   "Data can't split iso vs. pick-and-roll.")

with c2:
    st.markdown('<div class="hd">Second chances on their misses</div>', unsafe_allow_html=True)
    mt=V(r,"miss_total") or 0; ore=V(r,"oreb_total") or 0
    if mt==0:
        st.markdown('<div class="card"><span class="subtle">No tracked misses.</span></div>',unsafe_allow_html=True)
    else:
        pct=100*ore/mt
        st.markdown(f'<div class="card"><span class="bignum" style="color:{HOT}">{ore}</span>'
                    f'<span class="subtle"> of {mt} misses kept alive by the offense '
                    f'({pct:.0f}%)</span>', unsafe_allow_html=True)
        rb=jload(V(r,"reb_by"))
        inside=f'<div class="subtle" style="margin-top:10px">Cleaned up by:</div>{chips(rb)}' if rb else \
               '<div class="subtle" style="margin-top:10px">No offensive boards on his misses in the sample.</div>'
        st.markdown(inside+'</div>', unsafe_allow_html=True)
        st.caption("Where to crash: their misses that the offense recovered, and who recovered them.")
st.write("")

# ============ 3. WHAT THEY CREATE FOR TEAMMATES ============
st.markdown('<div class="hd">What they create for teammates — where to stand for a pass</div>',
            unsafe_allow_html=True)
at=V(r,"ast_total") or 0
if at==0:
    st.markdown('<span class="subtle">No tracked assists for this player in the sample.</span>',
                unsafe_allow_html=True)
else:
    az=jload(V(r,"ast_zones")); tg=jload(V(r,"ast_targets"))
    rim=sum(v for k,v in az.items() if k in RIM_ZONES)
    three=sum(v for k,v in az.items() if k in THREE_ZONES)
    ad=shots[shots["assister"]==sel]   # assist destinations (teammate makes off their pass)
    d1,d2=st.columns([1.1,1])
    with d1:
        amap=court_fig(430)
        def zcolor(z):
            if z in RIM_ZONES: return HOT
            if z in THREE_ZONES: return TEAL
            return GOLD
        for z,grp in ad.groupby("zoneBasic"):
            amap.add_trace(go.Scatter(x=grp["x"],y=grp["y"],mode="markers",
                marker=dict(size=13,color=zcolor(z),opacity=.85,line=dict(color="#0C0F14",width=1)),
                hovertext=[f"{nm} · {z}" for nm in grp["name"]],hoverinfo="text",showlegend=False))
        st.plotly_chart(amap,use_container_width=True,config={"displayModeBar":False})
        st.markdown(f'<div class="leg"><span style="color:{HOT}">● rim / paint feeds</span>'
                    f'<span style="color:{TEAL}">● kick-outs to three</span>'
                    f'<span style="color:{GOLD}">● mid-range</span></div>',unsafe_allow_html=True)
    with d2:
        st.markdown(f'<div class="card"><span class="subtle">{at} assists tracked · '
                    f'each dot is where a teammate scored off their pass</span>'
                    f'<div style="margin-top:10px"><span class="bignum" style="color:{HOT}">{rim}</span>'
                    f'<span class="subtle"> to the rim</span> &nbsp; '
                    f'<span class="bignum" style="color:{TEAL}">{three}</span>'
                    f'<span class="subtle"> to the arc</span></div>'
                    f'<div class="subtle" style="margin-top:12px">Most-fed teammates:</div>{chips(tg)}'
                    f'</div>', unsafe_allow_html=True)
st.write("")

# ============ 4. GETTING TO THE LINE & GIVING IT AWAY ============
st.markdown('<div class="hd">Getting to the line &amp; giving it away</div>', unsafe_allow_html=True)
def tile(col, num, unit, label, note, color=TEXT):
    col.markdown(
        f'<div class="card"><span class="bignum" style="color:{color}">{num}</span>'
        f'<span class="subtle"> {unit}</span>'
        f'<div style="font-size:12px;color:{DIM};text-transform:uppercase;letter-spacing:.1em;'
        f'margin-top:2px">{label}</div>'
        f'<div class="subtle" style="margin-top:8px;font-size:13px">{note}</div></div>',
        unsafe_allow_html=True)

o1,o2,o3=st.columns(3)
fta=V(r,"fta"); tov=V(r,"tov")
tile(o1, fta if fta is not None else "—", "per game", "Free throws drawn",
     "Foul-drawing collapses the defense and turns pressure into free points.",
     GOLD if (fta or 0)>=4 else TEXT)
tile(o2, tov if tov is not None else "—", "per game", "Turnovers",
     "How often the ball ends up on the floor when it runs through them.")
ltt=V(r,"to_tracked") or 0; lv=V(r,"live_to") or 0; pg=V(r,"pbp_games") or 0
if pg==0:
    lnote="No tracked play-by-play for live-ball detail."
    lnum="—"
elif ltt==0:
    lnote="No tracked turnovers in the play-by-play sample."; lnum="0"
else:
    lnote=(f"{lv} of {ltt} tracked giveaways were live-ball — steals that ran the other way. "
           f"Get back when you share the floor.")
    lnum=lv
tile(o3, lnum, f"of {ltt}" if pg and ltt else "", "Live-ball turnovers", lnote,
     HOT if lv and ltt and lv/ltt>=0.5 else TEXT)
st.write("")

# ============ 5. DEFENSIVE PROFILE — HOW TO COVER FOR THEM ============
st.markdown('<div class="hd">Defensive profile — what it produces &amp; how to cover</div>', unsafe_allow_html=True)
blk=V(r,"blk") or 0; stl=V(r,"stl") or 0; pf=V(r,"pf") or 0
st_=V(r,"steals_tracked") or 0; ss=V(r,"steal_score") or 0
bt=V(r,"blocks_tracked") or 0; brc=V(r,"block_rec") or 0

# --- block map: where they reject shots (the one locatable defensive event) ---
blocs=jload(V(r,"block_locs"))
bl,br_=st.columns([1.05,1])
with bl:
    st.markdown('<div style="font-size:12px;color:%s;text-transform:uppercase;'
                'letter-spacing:.12em;margin-bottom:6px">Where they block shots</div>'%MUTED,
                unsafe_allow_html=True)
    if blocs:
        bx=[p[0] for p in blocs]; by=[p[1] for p in blocs]
        bfig=court_fig(360)
        bfig.add_trace(go.Scatter(x=bx,y=by,mode="markers",
            marker=dict(size=16,color=TEAL,opacity=.75,line=dict(color="#fff",width=1.5),symbol="x"),
            hoverinfo="skip",showlegend=False))
        st.plotly_chart(bfig,use_container_width=True,config={"displayModeBar":False})
        rimb=sum(1 for p in blocs if p[1]<=70)
        st.caption(f"{len(blocs)} blocks located · {rimb} at the rim — each × is a shot they rejected")
    else:
        st.info("No blocks in the tracked games — not a shot-blocker.")
with br_:
    st.markdown('<div style="font-size:12px;color:%s;text-transform:uppercase;'
                'letter-spacing:.12em;margin-bottom:6px">Reading it</div>'%MUTED,unsafe_allow_html=True)
    st.markdown(
        f'<div class="card"><span class="subtle">Blocks are the only defensive event with a '
        f'location — placed at the shot they rejected. Steals and most fouls have none.</span>'
        f'<div style="margin-top:10px;font-size:14px">'
        + (f'Rejections cluster {"at the rim — a back-line protector you can pressure in front of." if (blocs and sum(1 for p in blocs if p[1]<=70)>=max(1,len(blocs)//2)) else "away from the rim — he contests on closeouts more than he anchors." if blocs else "&mdash;"}'
           if blocs else "Not a rim presence — keep your own man in front and don't expect help at the basket.")
        + '</div></div>', unsafe_allow_html=True)
st.write("")

# outcome sentences (what their defense produces), then the cover read (pretty generic, would require coaching input)
if st_>0:
    dstl=(f"<b style='color:{TEAL}'>{ss} of {st_}</b> steals led straight to a score. " +
          ("When he gambles and misses, be the safety behind him." if stl>=1.2
           else "Picks his spots rather than gambling."))
else:
    dstl=("Jumps passing lanes — be the safety when he gambles." if stl>=1.2
          else "Low steal rate — a contain-first defender who stays home.")
if bt>0:
    dblk=(f"<b style='color:{TEAL}'>{brc} of {bt}</b> blocks stayed with your team. " +
          ("Protects the rim — you can pressure out top." if blk>=0.8
           else "Occasional rim help, not a primary protector."))
else:
    dblk=("Protects the rim — you can pressure and deny out top; he's your backline."
          if blk>=0.8 else "Not a shot-blocker — don't count on rim help behind you.")
dpf=("Picks up fouls — help early so he doesn't have to reach, and watch foul trouble late."
     if pf>=2.5 else "Keeps himself clean — low foul rate, unlikely to be in early trouble.")

d1,d2,d3=st.columns(3)
tile(d1, stl, "stl / game", "Ball pressure → offense", dstl, TEAL if stl>=1.2 else TEXT)
tile(d2, blk, "blk / game", "Rim protection → possession", dblk, TEAL if blk>=0.8 else TEXT)
tile(d3, pf, "fouls / game", "Foul tendency", dpf, HOT if pf>=2.5 else TEXT)
st.caption("Per-game rates from the box score; steal→score and block→recovery are linked from the "
           "play-by-play. This data has no matchup or coverage tracking, so these are event outcomes "
           "and tendencies — not literal defensive assignments.")
st.write("")

# ============ WHERE YOU CAN HELP — soft spots framed as your job ============
st.markdown('<div class="hd">Where you can help</div>', unsafe_allow_html=True)
helps=[]
fg3a=V(r,"fg3a") or 0; fg3p=V(r,"fg3pct") or 0
ra=V(r,"za_rim") or 0; rm=V(r,"zm_rim") or 0
ftp=V(r,"ftpct"); fta=V(r,"fta") or 0
tov=V(r,"tov") or 0; att=V(r,"astto"); pf=V(r,"pf") or 0
diet={l:(V(r,f"diet_{k}") or 0) for k,l in ZONES}

if fg3a>=1.5 and fg3p<30:
    helps.append((f"Cold from three — {fg3p:.0f}% on {fg3a:.1f} a game",
        "His defender will sag off. Keep spacing wide so his man can't clog your drive, "
        "and be ready — when help comes off you, you're the open shooter."))
elif fg3a<0.7 and (V(r,'shots_tracked') or 0)>=15:
    helps.append(("Not a floor-spacer — barely shoots threes",
        "His man will sit in the paint. You provide the spacing: take the outside looks so "
        "he has room to operate, and cut behind the help he draws."))
if ra>=8 and 100*rm/ra<50:
    helps.append((f"Struggles to finish inside — {100*rm/ra:.0f}% at the rim on {int(ra)}",
        "Keep his driving lane clean and don't stand in the dunker spot — be the dump-off, "
        "and crash for the putback when he's contested."))
if att is not None and att<1.0 and tov>=1.5:
    helps.append((f"Loose with the ball — {tov:.1f} turnovers, {att:.1f} ast:to",
        "Give him an early, easy outlet and get open on time. Don't make him force a tough "
        "pass — show him a clean target before the defense loads up."))
if ftp is not None and ftp<65 and fta>=1.5:
    helps.append((f"Shaky from the line — {ftp:.0f}% on {fta:.1f} attempts",
        "Late and close, you'd rather have the ball; expect him to avoid contact, so be the "
        "one who draws the foul in the clutch."))
if pf>=2.8:
    helps.append((f"Picks up fouls — {pf:.1f} a game",
        "Help early so he doesn't have to reach, and be ready to switch onto his man when "
        "he's carrying fouls or sitting."))
topz=max(diet,key=diet.get) if diet else None
if topz and diet[topz]>=55 and (V(r,'shots_tracked') or 0)>=20:
    helps.append((f"Predictable — {diet[topz]:.0f}% of his shots come from one spot ({topz.lower()})",
        "Defenses load up there. Give him a second option: set a different screen or relocate "
        "so he's not forced into the same look every time."))

if not helps:
    st.markdown('<div class="card"><span class="subtle">No obvious soft spots in the tracked '
                'data — a clean complementary piece. Play your game and take what he creates.</span>'
                '</div>', unsafe_allow_html=True)
else:
    for i in range(0,len(helps),2):
        cols=st.columns(2)
        for col,(spot,how) in zip(cols,helps[i:i+2]):
            col.markdown(
                f'<div class="card"><div style="color:{HOT};font-weight:600;font-size:14px">{spot}</div>'
                f'<div style="margin-top:8px;font-size:14px;color:#D5DCE5">{how}</div></div>',
                unsafe_allow_html=True)
        st.write("")
st.caption("Soft spots are read from the tracked data against typical benchmarks, then framed as "
           "what a teammate can do about them. Thin samples mean tendencies, not verdicts.")
