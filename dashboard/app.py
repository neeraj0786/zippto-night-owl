"""Zippto Night Owl dashboard (Streamlit). Reads the aggregates written by analysis/run_all.py."""
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Zippto Night Owl', layout='wide')
agg = pd.read_csv('agg.csv')
cust = pd.read_csv('cust_week.csv')

st.title('Zippto Night Owl: are late-night orders making money?')
st.caption('Delivered orders after cleaning (duplicates, tests and refund rows removed; timestamps in IST). Margin is shown for weeks 9 to 16, after the night launch.')

with st.sidebar:
    st.header('Filters')
    cities = st.multiselect('City', sorted(agg.city.unique()), default=sorted(agg.city.unique()))
    bands = st.multiselect('Hour band', sorted(agg.hour_band.unique()), default=sorted(agg.hour_band.unique()))
    weeks = st.slider('Week', 1, 16, (1, 16))
    groups = st.multiselect('Experiment group', sorted(agg.experiment_group.unique()), default=sorted(agg.experiment_group.unique()))

f = agg[agg.city.isin(cities) & agg.hour_band.isin(bands) & agg.week.between(*weeks) & agg.experiment_group.isin(groups)]
c = cust[cust.city.isin(cities) & cust.hour_band.isin(bands) & cust.week.between(*weeks)]
orders = int(f.orders.sum())
gmv = float(f.gmv.sum())
per_cust = c.groupby('customer_id').n.sum()
k = st.columns(6)
k[0].metric('Orders', f'{orders:,}')
k[1].metric('GMV (INR)', f'{gmv/1e6:,.2f} M')
k[2].metric('AOV (INR)', f'{gmv/orders:,.1f}' if orders else '-')
k[3].metric('Margin per order (INR)', f'{f.cm.sum()/f.cm_orders.sum():,.1f}' if f.cm_orders.sum() else 'n/a (pre-launch)')
k[4].metric('Repeat rate', f'{(per_cust >= 2).mean()*100:,.1f}%' if len(per_cust) else '-')
k[5].metric('On-time', f'{f.on_time.sum()/orders*100:,.1f}%' if orders else '-')

left, right = st.columns(2)
weekly = f.groupby('week').agg(orders=('orders', 'sum'), gmv=('gmv', 'sum'), cm=('cm', 'sum'), cm_orders=('cm_orders', 'sum')).reset_index()
weekly['margin_per_order'] = weekly.cm / weekly.cm_orders.where(weekly.cm_orders > 0)
left.subheader('Orders by week')
left.bar_chart(weekly, x='week', y='orders')
right.subheader('Margin per order by week (INR)')
right.line_chart(weekly, x='week', y='margin_per_order')

st.subheader('By city and hour band')
pivot = f.groupby(['city', 'hour_band']).agg(orders=('orders', 'sum'), gmv=('gmv', 'sum'), cm=('cm', 'sum'), cm_orders=('cm_orders', 'sum'), on_time=('on_time', 'sum')).reset_index()
pivot['aov'] = (pivot.gmv / pivot.orders).round(1)
pivot['margin_per_order'] = (pivot.cm / pivot.cm_orders.where(pivot.cm_orders > 0)).round(1)
pivot['on_time_pct'] = (pivot.on_time / pivot.orders * 100).round(1)
st.dataframe(pivot[['city', 'hour_band', 'orders', 'aov', 'margin_per_order', 'on_time_pct']], use_container_width=True, hide_index=True)

st.subheader('Drill down: stores')
city = st.selectbox('City to drill into', cities or sorted(agg.city.unique()))
s = f[f.city == city].groupby('store_id').agg(orders=('orders', 'sum'), gmv=('gmv', 'sum'), cm=('cm', 'sum'), cm_orders=('cm_orders', 'sum')).reset_index()
s['margin_per_order'] = (s.cm / s.cm_orders.where(s.cm_orders > 0)).round(1)
st.dataframe(s[['store_id', 'orders', 'gmv', 'margin_per_order']].sort_values('margin_per_order'), use_container_width=True, hide_index=True)
