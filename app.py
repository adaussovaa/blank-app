import streamlit as st
import pandas as pd
from io import BytesIO
st.set_page_config(page_title='AI Consolidation Workbench', layout='wide')
if 'config' not in st.session_state: st.session_state.config={}
if 'uploaded_data' not in st.session_state: st.session_state.uploaded_data={}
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
 st.warning('Use synthetic data only. Uploaded data is held in the current browser session, not saved permanently.')
 year=st.number_input('Reporting year',2000,2100,2026)
 c1,c2=st.columns(2)
 actual=c1.number_input('Actual months (from January)',0,12,9)
 plan=c2.number_input('Plan months (through December)',0,12,3)
 if actual+plan!=12: st.error('Actual and Plan months must total 12.')
 names={'Combined Actual + Plan':'combined','Account mapping':'mapping','Hierarchy':'hierarchy','FX rates':'fx'}
 selected={}
 for label,key in names.items():
  selected[key]=st.file_uploader(label,type=['xlsx','csv'],key='file_'+key)
 if st.button('Upload and confirm data',type='primary'):
  if actual+plan!=12: st.error('Correct the month split first.')
  elif not all(selected.values()): st.error('Please select all four files before confirming.')
  else:
   try:
    data={key:(pd.read_csv(f,dtype={'Account':str}) if f.name.lower().endswith('.csv') else pd.read_excel(f,dtype={'Account':str})) for key,f in selected.items()}
    req={'combined':{'Period','Scenario','Entity','Account','Currency','Amount'},'mapping':{'Account','P&L line'},'hierarchy':{'Unit','Parent'},'fx':{'Period','Currency','Rate'}}
    errors=[]
    for key,columns in req.items():
     missing=columns-set(data[key].columns)
     if missing: errors.append(f'{key}: missing {", ".join(sorted(missing))}')
    if not errors:
     df=data['combined']
     expected={f'{int(year)}-{m:02d}':('Actual' if m<=actual else 'Plan') for m in range(1,13)}
     periods=df['Period'].astype(str).str.strip().str[:7]
     wrong=~periods.isin(expected) | (df['Scenario'].astype(str).str.strip().str.lower()!=periods.map(expected).str.lower())
     if wrong.any(): errors.append(f'{int(wrong.sum())} rows have incorrect period/scenario assignment.')
     if pd.to_numeric(df['Amount'],errors='coerce').isna().any(): errors.append('Combined file has invalid amounts.')
    if errors:
     for error in errors: st.error(error)
    else:
     st.session_state.uploaded_data=data
     st.session_state.upload_meta={'year':int(year),'actual_months':int(actual),'plan_months':int(plan)}
     st.success('All four datasets confirmed and available on the Rules and P&L pages in this session.')
   except Exception as exc: st.error(f'Upload failed: {exc}')
 if st.session_state.uploaded_data:
  st.subheader('Confirmed uploads')
  for label,key in names.items(): st.write(f'{label}: {len(st.session_state.uploaded_data[key])} rows')
  st.dataframe(st.session_state.uploaded_data['combined'].head(30),use_container_width=True)
elif page=='Consolidation Rules':
 st.title('Consolidation Rules')
 if st.session_state.uploaded_data:
  st.success('Confirmed upload available for review.')
  for label,key in [('Account mapping','mapping'),('Hierarchy','hierarchy'),('FX rates','fx')]:
   with st.expander('Imported '+label): st.dataframe(st.session_state.uploaded_data[key],use_container_width=True)
 else: st.info('Confirm the four files on Upload Data first.')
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
 st.warning('The table below is illustrative, NOT a calculated consolidation.')
 if st.session_state.uploaded_data:
  raw=st.session_state.uploaded_data['combined'].copy()
  raw['Amount']=pd.to_numeric(raw['Amount'])
  st.subheader('Imported source balances (before FX and eliminations)')
  st.caption('Amounts are in their original currencies; different currencies must not be summed together.')
  summary=raw.groupby(['Scenario','Currency','Account'],dropna=False,as_index=False)['Amount'].sum()
  st.dataframe(summary,use_container_width=True,hide_index=True)
 else: st.info('No confirmed uploads yet. Use Upload Data → Upload and confirm data.')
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
