import pandas as pd, zipfile
DATA_ZIP="zippto_dataset.zip"
def read_csv(name):
    with zipfile.ZipFile(DATA_ZIP) as z:
        return pd.read_csv(z.open(name+".csv"))
orders=read_csv("orders")
def to_ist(row):
    t=pd.Timestamp(row["created_at"])
    if row["source_system"]=="legacy_pos":
        if t.tzinfo is None:t=t.tz_localize("UTC")
        return t.tz_convert("Asia/Kolkata").tz_localize(None)
    return t.tz_convert("Asia/Kolkata").tz_localize(None) if t.tzinfo else t
orders["ist"]=[to_ist(r) for _,r in orders.iterrows()]
orders["city_clean"]=orders.city.str.strip().str.lower().replace({"bombay":"mumbai","bangalore":"bengaluru","blr":"bengaluru","gurgaon":"gurugram","hyd":"hyderabad"})
duplicates=int(orders.duplicated("order_id").sum())
clean=orders.drop_duplicates("order_id"); clean=clean[~clean.is_test].copy()
delivered=clean[clean.status=="DELIVERED"].copy()
launch=pd.Timestamp("2026-09-28")
since=delivered[delivered.ist.ge(launch)].copy()
night=since[since.ist.dt.hour.lt(4)].copy(); day=since[~since.ist.dt.hour.lt(4)].copy()
all_since=clean[clean.ist.ge(launch)]
net=(all_since[all_since.status=="DELIVERED"].groupby("city_clean").gmv.sum().add(all_since[all_since.status=="REFUNDED"].groupby("city_clean").gmv.sum(),fill_value=0).sort_values(ascending=False))
rider=read_csv("cost_rider_by_hour").set_index("hour").rider_cost_per_order.to_dict()
for df in (night,day):
    df["rider_cost"]=df.ist.dt.hour.map(rider)
    df["margin_before_store"]=.22*(df.gmv-df.discount)+df.delivery_fee-df.rider_cost-7
stores=read_csv("stores")
n_stores=stores[stores.night_enabled].store_id.nunique()
night_cost=n_stores*2300*56
night_cm=(night.margin_before_store.sum()-night_cost)/len(night)
day_cm=day.margin_before_store.mean()
city_stores=stores[stores.night_enabled].groupby("city").store_id.nunique()
city_cm={}
for c,g in night.groupby("city_clean"):
    proper={"bengaluru":"Bengaluru","mumbai":"Mumbai","gurugram":"Gurugram","hyderabad":"Hyderabad"}[c]
    city_cm[c]=(g.margin_before_store.sum()-city_stores.get(proper,0)*2300*56)/len(g)
repeat=night.groupby("customer_id").order_id.count()
refund=clean[clean.status=="REFUNDED"].copy()
refund["parent"]=refund.order_id.str.replace(r"-R$","",regex=True)
lookup=clean.drop_duplicates("order_id").set_index("order_id")
refund["parent_night"]=refund.parent.map(lookup.ist.dt.hour).lt(4)
refund_rates={}
for flag,label in [(True,"night"),(False,"day")]:
    base=since[since.ist.dt.hour.lt(4)==flag]
    rr=refund[refund.parent_night==flag]
    refund_rates[label]=-rr.gmv.sum()/base.gmv.sum()*100
exp=read_csv("experiment_assignment")
nexp=night.merge(exp,on="customer_id",how="left")
assigned=exp.groupby("experiment_group").customer_id.nunique()
per_user=nexp.groupby("experiment_group").order_id.count()/assigned
print("Q1 Clean delivered orders, 16 weeks:",len(delivered))
print("Q2 Net GMV by city:",net.to_dict())
print("Q3 Night share %:",len(night)/len(since)*100)
print("Q4 Night/day AOV:",night.gmv.mean(),day.gmv.mean())
print("Q5 Night/day on-time %:",(night.delivered_minutes<=night.promised_minutes).mean()*100,(day.delivered_minutes<=day.promised_minutes).mean()*100)
print("Q6 Night/day contribution margin/order:",night_cm,day_cm)
print("Q7 City night contribution margin/order:",city_cm)
print("Q8 Night repeat rate %:",repeat.ge(2).mean()*100)
print("Q9 Night/day refund rate %:",refund_rates)
print("Q10 Duplicate rows removed:",duplicates)
print("Q11 Raw UTC timestamp rows:",(orders.source_system=="legacy_pos").sum())
print("Q12 Orders/assigned user:",per_user.to_dict(),"Lift %:",(per_user.free_delivery/per_user.control-1)*100)
