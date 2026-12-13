import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title='AI Consolidation Workbench', page_icon='📊', layout='wide')
st.markdown('''<style>.block-container{padding-top:1.4rem;max-width:1300px}div[data-testid="stMetric"]{background:#f1f5f9;padding:15px;border-radius:12px}h1,h2,h3{color:#17365d}</style>''', unsafe_allow_html=True)

if 'runs' not in st.session_state: st.session_state.runs = []
if 'adjustments' not in st.session_state: st.session_state.adjustments = []
if 'setup' not in st.session_state: st.session_state.setup = {}

st.sidebar.title('◈ Consolidation Workbench')
page = st.sidebar.radio('Navigation', ['Home', 'New Consolidation', 'Upload Data', 'Consolidation Rules', 'Consolidated P&L', 'Ask AI'])
st.sidebar.divider()
st.sidebar.caption('Prototype v0.1 • UI demonstration only')
st.sidebar.warning('Use synthetic data only. No real consolidation calculations or AI connection yet.')

if page == 'Home':
    st.title('AI Consolidation Workbench')
    st.write('A guided workspace for financial and management consolidation.')
    a,b,c = st.columns(3)
    a.metric('Consolidation runs', len(st.session_state.runs))
    b.metric('Manual adjustments', len(st.session_state.adjustments))
    c.metric('MVP status', 'UI prototype')
    st.info('Start with **New Consolidation** in the left navigation. Then upload sample data, configure rules, and preview the report.')
    st.subheader('Your workflow')
    st.write('① Setup  →  ② Upload  →  ③ Configure rules  →  ④ Preview P&L  →  ⑤ Ask AI (future)')

elif page == 'New Consolidation':
    st.title('New Consolidation')
    with st.form('setup'):
        name = st.text_input('Consolidation name', 'Demo Group - December 2026')
        c1,c2 = st.columns(2)
        mode = c1.selectbox('Consolidation type', ['Management', 'Financial'])
        framework = c2.selectbox('Accounting framework', ['Management rules', 'IFRS', 'IFRS + management adjustments'])
        scenario = c1.selectbox('Scenario', ['Actual', 'Plan', 'Actual + Plan'])
        currency = c2.selectbox('Reporting currency', ['KZT', 'USD', 'EUR'])
        period = c1.selectbox('Reporting period', ['December 2026', 'November 2026', 'October 2026', 'Full year 2026'])
        analytic = c2.selectbox('Primary consolidation analytic', ['Project', 'Legal entity', 'Division', 'Business unit'])
        submitted = st.form_submit_button('Save setup', type='primary')
    if submitted:
        st.session_state.setup = dict(Name=name, Mode=mode, Framework=framework, Scenario=scenario, Currency=currency, Period=period, Analytic=analytic)
        st.success('Setup saved for this browser session.')
    if st.session_state.setup: st.json(st.session_state.setup)

elif page == 'Upload Data':
    st.title('Upload Data')
    st.caption('Upload Excel/CSV files for interface testing. Files are not persisted or consolidated in this UI prototype.')
    for label in ['Actual data', 'Plan data', 'Account mapping', 'Consolidation hierarchy', 'FX rates']:
        with st.expander(label, expanded=label=='Actual data'):
            f = st.file_uploader('Select file', type=['xlsx','csv'], key='upload_'+label)
            if f:
                try:
                    df = pd.read_csv(f) if f.name.lower().endswith('.csv') else pd.read_excel(f)
                    st.success(f'Loaded {len(df):,} rows for preview.')
                    st.dataframe(df.head(20), use_container_width=True)
                    missing = df.isna().sum()
                    st.caption(f'Missing values in previewed file: {int(missing.sum())}')
                except Exception as e: st.error(f'Unable to preview file: {e}')
    st.info('Validation and cross-file reconciliation will be connected in the calculation-engine version.')

elif page == 'Consolidation Rules':
    st.title('Consolidation Rules')
    tabs = st.tabs(['Account mapping', 'Hierarchy', 'FX', 'IC eliminations', 'Manual adjustments'])
    with tabs[0]:
        st.write('Example mapping configuration (illustrative).')
        st.data_editor(pd.DataFrame([{'Source account':'4000','P&L line':'Revenue','Sign':1},{'Source account':'5000','P&L line':'COGS','Sign':-1}]), num_rows='dynamic', use_container_width=True, key='map_editor')
    with tabs[1]:
        st.data_editor(pd.DataFrame([{'Unit':'Project Alpha','Parent':'Division North','Type':'Project'},{'Unit':'Division North','Parent':'Group','Type':'Division'}]), num_rows='dynamic', use_container_width=True, key='hier_editor')
    with tabs[2]:
        st.data_editor(pd.DataFrame([{'Period':'2026-12','Currency':'USD','Rate type':'Average','Rate to KZT':500.0}]), num_rows='dynamic', use_container_width=True, key='fx_editor')
    with tabs[3]:
        st.write('IC matching and eliminations will be added to the deterministic calculation engine.')
        st.checkbox('Show only IC transactions', value=True)
        st.selectbox('IC handling', ['Review before elimination', 'Manual only'], key='ic_handling')
    with tabs[4]:
        with st.form('adjust'):
            unit = st.text_input('Entity / project', 'Project Alpha')
            account = st.selectbox('P&L line', ['Revenue','COGS','OPEX'])
            amount = st.number_input('Adjustment amount', value=0.0)
            reason = st.text_input('Reason')
            if st.form_submit_button('Add adjustment'):
                if not reason.strip(): st.error('Please provide a reason.')
                else:
                    st.session_state.adjustments.append({'Unit':unit,'P&L line':account,'Amount':amount,'Reason':reason})
                    st.success('Adjustment added to UI session (not posted).')
        st.dataframe(pd.DataFrame(st.session_state.adjustments, columns=['Unit','P&L line','Amount','Reason']), use_container_width=True)
    st.warning('These controls are interface prototypes. Edited mapping, hierarchy and FX tables do not yet drive calculations.')

elif page == 'Consolidated P&L':
    st.title('Consolidated P&L')
    st.warning('Illustrative synthetic figures only. This is NOT a calculated consolidation result.')
    c1,c2,c3 = st.columns(3)
    c1.selectbox('Scenario', ['Actual', 'Plan'], key='report_scenario')
    c2.selectbox('Period', ['December 2026','Full year 2026'], key='report_period')
    c3.selectbox('Analytic', ['Group', 'Division North', 'Project Alpha'], key='report_analytic')
    rows = [('Revenue',1500,-200,10),('COGS',-900,180,-5),('Gross profit',600,-20,5),('OPEX',-300,0,-15),('EBITDA',300,-20,-10)]
    df = pd.DataFrame(rows, columns=['P&L line','Unconsolidated','IC elimination','Manual adjustment'])
    df['Consolidated'] = df[['Unconsolidated','IC elimination','Manual adjustment']].sum(axis=1)
    st.dataframe(df, use_container_width=True, hide_index=True)
    buf=BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as writer: df.to_excel(writer, index=False, sheet_name='Illustrative PL')
    st.download_button('Download illustrative P&L (Excel)', buf.getvalue(), file_name='illustrative_pl.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    if st.button('Record demo preview', type='primary'):
        st.session_state.runs.append('Illustrative preview')
        st.success('Demo preview recorded in this browser session.')

elif page == 'Ask AI':
    st.title('Ask AI')
    st.info('AI is not connected in this front-end prototype. This page demonstrates the intended experience.')
    for example in ['Why is EBITDA below plan?', 'Show unmatched IC transactions', 'Explain FX impact on revenue']:
        st.button(example, key=example, on_click=lambda text=example: st.session_state.update({'question':text}))
    q=st.text_area('Ask a consolidation question', value=st.session_state.get('question',''), placeholder='Ask about consolidated results...')
    if st.button('Ask', type='primary'):
        if not q.strip(): st.warning('Enter a question first.')
        else: st.warning('AI is not connected yet. No financial answer has been generated.')
