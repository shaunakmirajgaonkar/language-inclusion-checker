
import re
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

BASE=Path(__file__).parent
REQ=["notice_id","notice_title","primary_language","notice_text","target_reading_level","available_languages","required_languages","emergency_notice","translated_version_available","action_steps_present","contact_information_present","publication_channels"]

def lst(x):
    return [v.strip() for v in str(x).split(";") if v.strip() and str(x)!="nan"]
def words(x): return re.findall(r"\b[\w'-]+\b",str(x),re.UNICODE)
def sents(x): return [s for s in re.split(r"[.!?।॥]+",str(x)) if s.strip()]
def readability(x):
    w=words(x); s=sents(x)
    if len(w)<5:return 50
    syl=sum(max(1,len(re.findall(r"[aeiouy]+",z.lower()))) for z in w)
    grade=.39*(len(w)/max(1,len(s)))+11.8*(syl/len(w))-15.59
    return float(np.clip(100-(grade-5)*8,20,100))
def clarity(x):
    w=words(x); s=sents(x)
    if not w:return 0
    return float(np.clip(100-max(0,len(w)/max(1,len(s))-14)*4-max(0,len(w)-180)/12,20,100))
def score(r):
    req=set(lst(r.required_languages)); av=set(lst(r.available_languages))
    cov=100 if not req else len(req&av)/len(req)*100
    read=readability(r.notice_text); clear=clarity(r.notice_text)
    action=100 if str(r.action_steps_present).lower() in ("yes","true","1") else 25
    contact=100 if str(r.contact_information_present).lower() in ("yes","true","1") else 35
    trans=100 if str(r.translated_version_available).lower() in ("yes","true","1") else 40
    emergency=str(r.emergency_notice).lower() in ("yes","true","1")
    weights=(.25,.20,.15,.25,.10,.05) if emergency else (.30,.25,.20,.15,.05,.05)
    vals=[cov,read,clear,action,contact,trans]
    return round(sum(a*b for a,b in zip(weights,vals)),1), dict(zip(["Language coverage","Reading accessibility","Clarity","Action steps","Contact information","Translation availability"],map(lambda x:round(x,1),vals)))
def cls(x):
    return "Inclusive" if x>=80 else "Needs Improvement" if x>=60 else "Limited" if x>=40 else "Critical Review"

st.set_page_config(page_title="LinguaAccess Local",page_icon="🌐",layout="wide")
st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#f8fbff,#eef5ff,#f8fafc);color:#172033}
.block-container{max-width:1450px;padding-top:1.5rem}
.hero,.card{background:#fff;border:1px solid #dce4ee;border-radius:20px;box-shadow:0 8px 26px #0f172a0b}
.hero{padding:28px 32px}.hero h1{color:#10213f;margin:8px 0}.hero p{color:#607089}
.card{padding:18px}.badge{display:inline-block;background:#eaf2ff;color:#1d4ed8;border:1px solid #cfe0ff;border-radius:99px;padding:5px 10px;margin-right:5px;font-size:12px;font-weight:700}
[data-testid="stMetricValue"]{color:#10213f!important}.section{font-size:1.25rem;font-weight:800;color:#10213f;margin:22px 0 10px}
.stTextArea textarea,.stTextInput input{background:#fff!important;color:#172033!important}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><span class="badge">LOCAL-FIRST</span><span class="badge">NO API</span><span class="badge">EXPLAINABLE</span><span class="badge">LANGUAGE ACCESS</span><h1>🌐 LinguaAccess Local</h1><p>Public-notice language inclusion and reading-level decision support for government and emergency communications.</p></div>',unsafe_allow_html=True)

with st.sidebar:
    page=st.radio("Workspace",["Overview","Notice Review","Priority Board","Data Lab"])
    st.markdown("---"); st.caption("100% local processing • No external APIs")

upload=st.file_uploader("Optional: replace local public-notice dataset",type=["csv"]) if page=="Data Lab" else None
df=pd.read_csv(upload) if upload else pd.read_csv(BASE/"data/public_notice_registry.csv")
missing=[c for c in REQ if c not in df.columns]
if missing: st.error("Missing required columns: "+", ".join(missing)); st.stop()
out=[]; factors=[]
for _,r in df.iterrows():
    a,b=score(r);out.append(a);factors.append(b)
df["inclusion_score"]=out;df["classification"]=df.inclusion_score.map(cls)

if page=="Overview":
    st.markdown('<div class="section">Communication accessibility snapshot</div>',unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    a.metric("Notices reviewed",len(df));b.metric("Average score",f"{df.inclusion_score.mean():.1f}")
    c.metric("Inclusive",int((df.classification=="Inclusive").sum()));d.metric("Priority review",int((df.inclusion_score<60).sum()))
    l,r=st.columns([1.2,1])
    with l:
        fig=px.histogram(df,x="inclusion_score",nbins=10,title="Inclusion score distribution")
        fig.update_layout(template="simple_white",height=330);st.plotly_chart(fig,use_container_width=True)
    with r:
        q=df.classification.value_counts().reset_index();q.columns=["classification","count"]
        fig=px.pie(q,names="classification",values="count",hole=.55,title="Review status")
        fig.update_layout(template="simple_white",height=330);st.plotly_chart(fig,use_container_width=True)
    st.dataframe(df[["notice_id","notice_title","primary_language","inclusion_score","classification","emergency_notice"]].sort_values("inclusion_score"),use_container_width=True,hide_index=True)

elif page=="Notice Review":
    st.markdown('<div class="section">Individual notice review</div>',unsafe_allow_html=True)
    nid=st.selectbox("Select notice",df.notice_id.tolist());r=df[df.notice_id==nid].iloc[0];sc,f=score(r)
    a,b,c=st.columns(3);a.metric("Inclusion score",f"{sc}/100");b.metric("Classification",cls(sc));c.metric("Primary language",r.primary_language)
    st.markdown("#### Notice text");st.info(str(r.notice_text))
    st.markdown("#### Factor-level review")
    cols=st.columns(3)
    for i,(k,v) in enumerate(f.items()): cols[i%3].metric(k,f"{v:.0f}/100")
    req=set(lst(r.required_languages));av=set(lst(r.available_languages));gap=sorted(req-av)
    if gap: st.warning("Potential language-access gap: "+", ".join(gap))
    if str(r.emergency_notice).lower()=="yes" and str(r.action_steps_present).lower()!="yes": st.warning("Emergency notice without clear action steps needs human review.")

elif page=="Priority Board":
    st.markdown('<div class="section">Priority communication review board</div>',unsafe_allow_html=True)
    t=st.slider("Show notices below this score",0,100,60);p=df[df.inclusion_score<t].sort_values("inclusion_score")
    st.caption("Priority is a screening signal only; confirm needs with qualified communication reviewers.")
    st.dataframe(p[["notice_id","notice_title","primary_language","inclusion_score","classification","emergency_notice"]],use_container_width=True,hide_index=True)
    if len(p): st.download_button("Download priority CSV",p.to_csv(index=False),"priority_notice_review.csv","text/csv")

else:
    st.markdown('<div class="section">Data Lab</div>',unsafe_allow_html=True)
    st.success(f"Current local dataset is valid • {len(df)} records")
    st.code(", ".join(REQ))
    st.dataframe(df,use_container_width=True,hide_index=True)
    ex=df.copy();ex["factor_explanations"]=["; ".join(f"{k}: {v:.0f}" for k,v in z.items()) for z in factors]
    st.download_button("Download scored CSV",ex.to_csv(index=False),"scored_public_notices.csv","text/csv")
st.markdown("---");st.caption("LinguaAccess Local • 100% local processing • No external APIs • Decision support")
