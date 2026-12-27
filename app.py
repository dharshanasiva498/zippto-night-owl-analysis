import streamlit as st, pandas as pd, zipfile
st.set_page_config(page_title="Zippto Night Owl",layout="wide")
st.title("Zippto Night Owl | Night Delivery Profitability")
st.caption("India AI Open · Data Analyst (Gen AI) · 16-week dataset")
@st.cache_data
def read_csv(name):
    with zipfile.ZipFile("zippto_dataset.zip") as z:return pd.read_csv(z.open(name+".csv"))
@st.cache_data
def load():
    o=read_csv("orders")
    def to_ist(r):
        t=pd.Timestamp(r.created_at)
        if r.source_system=="legacy_pos":
            if t.tzinfo is None:t=t.tz_localize("UTC")
            return t.tz_convert("Asia/Kolkata").tz_localize(None)
        return t.tz_convert("Asia/Kolkata").tz_localize(None) if t.tzinfo else t
    o["ist"]=[to_ist(r) for _,r in o.iterrows()]
    o["city_clean"]=o.city.str.strip().str.lower().replace({"bombay":"mumbai","bangalore":"bengaluru","blr":"bengaluru","gurgaon":"gurugram","hyd":"hyderabad"})
    dup=o.duplicated("order_id").sum()
    c=o.drop_duplicates("order_id");c=c[~c.is_test].copy()
    d=c[c.status=="DELIVERED"].copy()
    s=d[d.ist.ge(pd.Timestamp("2026-09-28"))].copy()
    s["night"]=s.ist.dt.hour.lt(4)
    return o,c,d,s,dup
raw,clean,delivered,since,dups=load()
night=since[since.night];day=since[~since.night]
st.subheader("Executive overview")
a,b,c,d=st.columns(4)
a.metric("Clean delivered orders · 16 weeks",f"{len(delivered):,}")
b.metric("Night order share",f"{len(night)/len(since):.2%}")
c.metric("Night AOV",f"₹{night.gmv.mean():,.2f}")
d.metric("Day AOV",f"₹{day.gmv.mean():,.2f}")
st.subheader("Night vs day operations")
ops=pd.DataFrame({"Period":["Night (00:00–04:00 IST)","Day"],"Orders":[len(night),len(day)],"AOV (₹)":[night.gmv.mean(),day.gmv.mean()],"On-time %":[(night.delivered_minutes<=night.promised_minutes).mean()*100,(day.delivered_minutes<=day.promised_minutes).mean()*100]})
st.dataframe(ops,use_container_width=True,hide_index=True)
st.bar_chart(ops.set_index("Period")[["Orders"]])
st.subheader("Net GMV by city since launch")
alls=clean[clean.ist.ge(pd.Timestamp("2026-09-28"))]
gmv=alls[alls.status=="DELIVERED"].groupby("city_clean").gmv.sum().add(alls[alls.status=="REFUNDED"].groupby("city_clean").gmv.sum(),fill_value=0).sort_values(ascending=False)
st.bar_chart(gmv)
st.dataframe(gmv.rename("Net GMV (₹)").reset_index(),use_container_width=True,hide_index=True)
st.subheader("Data quality")
st.write({"Duplicate order rows removed":int(dups),"Raw UTC timestamp rows":int((raw.source_system=="legacy_pos").sum()),"Clean delivered orders":len(delivered)})
st.info("See analysis.py for reproducible calculations for all 12 business questions and the report for the CFO memo.")
