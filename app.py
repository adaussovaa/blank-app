import streamlit as st
import pandas as pd
from io import BytesIO
st.set_page_config(page_title='AI Consolidation Workbench', layout='wide')
if 'config' not in st.session_state: st.session_state.config={}
if 'adjustments' not in st.session_state: st.session_state.adjustments=[]
if 'months_actual' not in st.session_state: st.session_state.months_actual=9
if 'months_plan' not in st.session_state: st.session_state.months_plan=3
st.sidebar.title('AI Consolidation Workbench')
page=st.sidebar.radio('Pages',['Home','New Consolidation','Upload Data','Consolidation Rules','Consolidated P&L','Ask AI'])
st.sidebar.caption('UI prototype: calculations and AI not connected')
if page=='Home':
 st.title('AI Consolidation Workbench')
 st.info('Create a consolidation, upload synthetic data, configure rules, and preview the illustrative P&L.')
 st.write('Setup → Upload → Rules → P&L → Ask AI')
elif page=='New Consolidation':
 st.title('New Consolidation')
 with st.form('new_consolidation_form'):
  name=st.text_input('Name','Demo Group')
  mode=st.selectbox('Consolidation type',['Management'])
  st.caption('Accounting consolidation: unavailable in this MVP')
  framework=st.selectbox('Accounting framework',['Management'])
  st.caption('IFRS and IFRS + management adjustments: unavailable in this MVP')
  period=st.text_input('Reporting year','2026')
  scenario=st.selectbox('Scenario',['Actual + Plan'])
  currency=st.selectbox('Reporting currency',['KZT','USD','EUR'])
  analytic=st.selectbox('Primary analytic',['Project','Legal entity','Division'])
  save=st.form_submit_button('Save setup')
 if save:
  st.session_state.config={'Name':name,'Type':mode,'Framework':framework,'Period':period,'Scenario':scenario,'Currency':currency,'Analytic':analytic}
  st.success('Saved for this browser session')
 if st.session_state.config: st.json(st.session_state.config)
elif page=='Upload Data':
 st.title('Upload Data')
 st.warning('Only use fictional data in this public prototype.')
 st.subheader('Actual + Plan period split')
 year=st.number_input('Reporting year',min_value=2000,max_value=2100,value=2026,step=1)
 c1,c2=st.columns(2)
 actual_months=c1.number_input('Number of Actual months',min_value=0,max_value=12,value=st.session_state.months_actual,step=1)
 plan_months=c2.number_input('Number of Plan months',min_value=0,max_value=12,value=st.session_state.months_plan,step=1)
 st.session_state.months_actual=int(actual_months)
 st.session_state.months_plan=int(plan_months)
 valid_split=(actual_months+plan_months==12)
 if not valid_split: st.error('Actual months + Plan months must equal 12 for this full-year MVP.')
 else:
  st.success(f'Actual: Jan–{pd.Timestamp(int(year),int(actual_months),1):%b} ({actual_months} months)' if actual_months else 'Actual: none')
  st.info(f'Plan: remaining {plan_months} month(s), through December.' if plan_months else 'Plan: none')
 st.subheader('Combined Actual + Plan file')
 st.caption('One Excel/CSV file. Required columns: Period (YYYY-MM), Scenario (Actual or Plan), Entity, Account, Currency, Amount. Optional: Project, IC Partner.')
 combined=st.file_uploader('Upload combined Actual + Plan',type=['xlsx','csv'],key='combined_actual_plan')
 if combined:
  try:
   df=pd.read_csv(combined) if combined.name.lower().endswith('.csv') else pd.read_excel(combined)
   st.dataframe(df.head(40),use_container_width=True)
   required={'Period','Scenario','Entity','Account','Currency','Amount'}
   missing=required-set(df.columns)
   if missing: st.error('Missing required columns: '+', '.join(sorted(missing)))
   elif not valid_split: st.error('Correct the month split before validation.')
   else:
    expected={f'{int(year)}-{m:02d}': ('Actual' if m<=actual_months else 'Plan') for m in range(1,13)}
    period=df['Period'].astype(str).str.strip().str[:7]
    scenario=df['Scenario'].astype(str).str.strip().str.lower()
    bad=~period.isin(expected) | (scenario!=period.map(expected).str.lower())
    numeric=pd.to_numeric(df['Amount'],errors='coerce')
    bad=bad | numeric.isna()
    if bad.any(): st.error(f'{int(bad.sum())} row(s) have a period/scenario mismatch, invalid period, or nonnumeric amount.'); st.dataframe(df.loc[bad].head(30))
    else: st.success(f'{len(df)} rows passed basic period, scenario and amount checks (not consolidated).')
  except Exception as exc: st.error(f'Could not read file: {exc}')
 for kind in ['Account mapping','Hierarchy','FX rates']:
  with st.expander(kind,expanded=kind=='Actual'):
   f=st.file_uploader('Upload Excel or CSV',type=['xlsx','csv'],key='upload_'+kind)
   if f:
    try:
     df=pd.read_csv(f) if f.name.lower().endswith('.csv') else pd.read_excel(f)
     st.write(f'{len(df)} rows loaded for preview')
     st.dataframe(df.head(30),use_container_width=True)
    except Exception as exc: st.error(f'Could not read file: {exc}')
elif page=='Consolidation Rules':
 st.title('Consolidation Rules')
 t=st.tabs(['Mapping','Hierarchy','FX','IC','Manual adjustments'])
 with t[0]: st.data_editor(pd.DataFrame([{'Account':'4000','P&L line':'Revenue'},{'Account':'5000','P&L line':'COGS'}]),num_rows='dynamic',key='mapping_editor')
 with t[1]: st.data_editor(pd.DataFrame([{'Unit':'Project A','Parent':'Division A'}]),num_rows='dynamic',key='hierarchy_editor')
 with t[2]: st.data_editor(pd.DataFrame([{'Currency':'USD','Period':'2026-12','Average rate':500.0}]),num_rows='dynamic',key='fx_editor')
 with t[3]: st.info('IC matching will be added with the calculation engine.')
 with t[4]:
  with st.form('adjustment_form'):
   unit=st.text_input('Unit','Project A')
   line=st.selectbox('P&L line',['Revenue','COGS','OPEX'])
   amount=st.number_input('Adjustment',value=0.0)
   reason=st.text_input('Reason')
   add=st.form_submit_button('Add adjustment')
  if add:
   if not reason.strip(): st.error('Reason is required')
   else:
    st.session_state.adjustments.append({'Unit':unit,'P&L line':line,'Amount':amount,'Reason':reason})
    st.success('Added to session (not posted)')
  st.dataframe(pd.DataFrame(st.session_state.adjustments,columns=['Unit','P&L line','Amount','Reason']))
 st.warning('Rules are illustrative and do not yet drive calculations.')
elif page=='Consolidated P&L':
 st.title('Consolidated P&L')
 st.warning('Fictional demonstration figures, NOT a calculated consolidation.')
 st.selectbox('Scenario',['Actual + Plan'])
 data=[('Revenue',1500,-200,10),('COGS',-900,180,-5),('Gross profit',600,-20,5),('OPEX',-300,0,-15),('EBITDA',300,-20,-10)]
 df=pd.DataFrame(data,columns=['P&L line','Unconsolidated','IC','Manual adjustment'])
 df['Consolidated']=df[['Unconsolidated','IC','Manual adjustment']].sum(axis=1)
 st.dataframe(df,use_container_width=True,hide_index=True)
 output=BytesIO()
 with pd.ExcelWriter(output,engine='openpyxl') as writer: df.to_excel(writer,index=False)
 st.download_button('Download illustrative Excel',output.getvalue(),'illustrative_pl.xlsx')
else:
 st.title('Ask AI')
 q=st.text_area('Your consolidation question')
 if st.button('Ask'):
  if not q.strip(): st.warning('Enter a question.')
  else: st.info('AI is not connected yet.')
