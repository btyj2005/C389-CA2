import html, json, uuid
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from logic import today_sg, streak, missed_yesterday, weekly, money, valid_webhook, seed

st.set_page_config(page_title='HabitFlow | Personal productivity', page_icon='◈', layout='wide', initial_sidebar_state='expanded')
T = today_sg()
S = st.session_state
# bg, surface, ink, muted, border, accent, bright, light, deep, deep2, on_accent
PALETTES = {
    'Signature': ('#f5f5f3','#ffffff','#242523','#61645f','#e1e2df','#514338','#b99b79','#e9d9c3','#272827','#61503e','#ffffff'),
    'Monochrome': ('#f4f5f7','#ffffff','#17191d','#5c626d','#e2e5e9','#303640','#9ba4b1','#d9dfe7','#17191d','#515a67','#ffffff'),
    'Sandstone': ('#faf6f0','#fffdf9','#342d28','#6e6056','#e8dfd4','#8b4d33','#d6a77a','#f2dcc3','#382d29','#80583d','#ffffff'),
    'Harbour': ('#f2f5f7','#ffffff','#21303d','#536572','#dfe6eb','#245b71','#85b0bf','#d2e8ed','#23323e','#365b69','#ffffff'),
    'Midnight': ('#111418','#1b2027','#f2f4f7','#b1bdcb','#343d48','#c7d4e6','#859bb8','#d5e1ee','#252c36','#48566a','#161c24'),
}
if 'habits' not in S:
    S.habits, S.expenses = seed(T)
    S.sample = True
    S.chat = []
    S.webhook = ''
    S.budget = 300.0
    S.theme_choice = next(iter(PALETTES))
    S.motion = True
    S.confirm_delete = None
if 'page' not in S: S.page = 'Overview'
if S.get('theme_choice') not in PALETTES: S.theme_choice = 'Signature'

bg,surface,ink,muted,border,accent,bright,light,deep,deep2,on_accent = PALETTES[S.theme_choice]
css = (Path(__file__).with_name('style.css')).read_text(encoding='utf-8')
css = css.replace('/*TOKENS*/', f':root{{--bg:{bg};--surface:{surface};--ink:{ink};--muted:{muted};--border:{border};--accent:{accent};--bright:{bright};--light:{light};--deep:{deep};--deep2:{deep2};--on-accent:{on_accent};--scheme:{"dark" if S.theme_choice == "Midnight" else "light"};}}')

css += """
.history-scroll{max-height:390px;overflow:auto;border:1px solid var(--border);border-radius:12px;background:var(--surface)}
.history-table{width:100%;border-collapse:collapse;text-align:left;color:var(--ink);font-family:var(--body);font-size:.85rem}
.history-table th{position:sticky;top:0;z-index:1;padding:12px 14px;background:var(--surface);color:var(--muted);font-size:.75rem;border-bottom:1px solid var(--border)}
.history-table td{padding:13px 14px;border-bottom:1px solid var(--border);vertical-align:middle;overflow-wrap:anywhere}
.history-table tbody tr:last-child td{border-bottom:0}
.history-table tbody tr{transition:background-color .22s var(--ease)}
.history-table tbody tr:hover{background:color-mix(in srgb,var(--accent) 6%,var(--surface))}
.history-table td small{display:block;color:var(--muted);font-size:.75rem;margin-top:3px}
.history-table td:first-child{white-space:nowrap}
.history-table .streak{white-space:nowrap}
@media(max-width:640px){.history-table td,.history-table th{padding:10px 8px}.history-table{font-size:.78rem}.history-table .streak{font-size:.68rem}}
"""

if not S.motion:
    css += '\n.stApp *, .stApp *::before, .stApp *::after {animation:none!important;transition:none!important;}'
st.html(f'<style>{css}</style>')

with st.sidebar:
    st.html('<div class="brand"><span class="brandmark" aria-hidden="true">◈</span><span>HabitFlow<small>Personal workspace</small></span></div>')
    st.radio('Workspace', ['Overview','My habits','Finance','AI coach','Settings'], key='page', label_visibility='collapsed', format_func=lambda x: {'Overview':'▦   Overview','My habits':'✓   My habits','Finance':'▤   Finance','AI coach':'✧   AI assistant','Settings':'⚙   Settings'}[x])
    st.divider()
    st.html('<div class="sidebar-label">Appearance</div>')
    st.selectbox('Colour theme', list(PALETTES), key='theme_choice')
    st.toggle('Live colour animation', key='motion')
    st.html('<div class="sidebar-status"><span class="status-dot"></span>' + ('Chat URL configured' if S.webhook else 'Local demo · n8n disconnected') + '</div>')
    st.caption('HabitFlow · C389 CA2')

E = html.escape
KEY = T.isoformat()
done = sum(KEY in h['days'] for h in S.habits)
count = len(S.habits)
rate = round(100*done/count) if count else 0
month = T.strftime('%Y-%m')
spent = money(S.expenses,month)
missed = [h for h in S.habits if missed_yesterday(h,T)]

def heading(title, subtitle):
    st.html(f'<div class="pagehead"><div class="date-line">{T.strftime("%A, %d %B %Y")} </div><h1>{E(title)}</h1><p>{E(subtitle)}</p></div>')


def stat(label, value, detail, symbol):
    st.html(f'<div class="stat"><div class="stat-top"><span class="stat-label">{E(label)}</span><span class="stat-icon" aria-hidden="true">{symbol}</span></div><div class="stat-value">{E(str(value))}</div><div class="stat-detail">{E(detail)}</div></div>')


def habit_rows():
    if not S.habits:
        st.info('No habits yet. Add your first daily habit from My habits.')
    for h in S.habits:
        with st.container(key="habit_"+h["id"], border=False):
            a,b,c = st.columns([4.5,2,2.2], gap="small", vertical_alignment='center')
            completed = KEY in h['days']
            with a:
                icon = {'Learning':'↗','Wellness':'◉','Movement':'↟','Productivity':'▦','Other':'◇'}.get(h['category'],'◇')
                st.html(f'<div class="habit-info"><span class="habit-icon" aria-hidden="true">{icon}</span><div><div class="habit-name">{E(h["name"])}</div><div class="muted">{E(h["category"])} · Daily</div></div></div>')
            with b: st.html(f'<span class="streak">{streak(h["days"],T)} day streak</span>')
            with c:
                if st.button('✓ Completed' if completed else 'Mark done', key='done_'+h['id'], use_container_width=True, type='secondary' if completed else 'primary'):
                    if completed: h['days'].remove(KEY)
                    else: h['days'].append(KEY); st.toast('Habit completed!')
                    st.rerun()


def weekly_chart():
    rows = weekly(S.habits,T)
    bars = ''.join(f'<div class="barcol {"current" if i==6 else ""}" style="--delay:{i*45}ms"><span class="barcount">{v}/{n}</span><div class="bartrack" role="img" aria-label="{d}: {v} of {n} habits completed"><div class="barfill" style="--height:{(100*v/n if n else 0):.1f}%"></div></div><span class="bar-day">{d}</span></div>' for i,(d,v,n) in enumerate(rows))
    total = sum(v for _,v,_ in rows)
    possible = sum(n for _,_,n in rows)
    st.html(f'<div class="chart-summary"><strong>{round(100*total/possible) if possible else 0}%</strong><span>completion across the week</span></div><div class="chart">{bars}</div><div class="chart-caption"><span class="legend-dot"></span> Completed / scheduled habits</div>')


def add_habit():
    with st.form('new_habit',clear_on_submit=True):
        name = st.text_input('Habit name', placeholder='e.g. Read 10 pages',max_chars=80)
        cat = st.selectbox('Category',['Wellness','Learning','Movement','Productivity','Other'])
        if st.form_submit_button('Add daily habit', type='primary'):
            name = name.strip()
            if not name: st.warning('Enter a habit name.')
            elif any(h['name'].casefold()==name.casefold() for h in S.habits): st.warning('That habit already exists.')
            else:
                S.habits.append(dict(id=uuid.uuid4().hex,name=name,category=cat,start=KEY,days=[])); st.rerun()


def habit_history():
    """Read-only presentation of the local demo's completed habit records."""
    import csv
    import io
    from datetime import date

    with st.container(key='panel_history', border=False):
        st.subheader('Habit history')
        st.caption('Completed routines · Local session preview, not synced to Google Sheets.')
        rows = sorted(
            [(day, h['name'], h['category']) for h in S.habits for day in set(h['days'])],
            key=lambda row: (row[0], row[1].casefold()), reverse=True
        )
        names = sorted({h['name'] for h in S.habits}, key=str.casefold)
        a, b, c = st.columns([1, 1, 1], gap='small')
        with a:
            selected = st.selectbox('Habit', [None] + names,
                                    format_func=lambda name: name if name is not None else 'All habits',
                                    key='history_habit')
        with b:
            period = st.selectbox('Date range', ['All dates', 'Last 7 days', 'Last 30 days', 'Custom dates'],
                                  key='history_period')
        with c:
            query = st.text_input('Search', placeholder='Search habit or category', key='history_search').strip().casefold()
        if period == 'Custom dates':
            earliest = min((date.fromisoformat(row[0]) for row in rows), default=T)
            dates = st.date_input('From / to', value=(earliest, T), max_value=T, key='history_dates')
            if len(dates) != 2:
                st.info('Select both a start and an end date.')
                return
            start, end = (d.isoformat() for d in dates)
        elif period in ('Last 7 days', 'Last 30 days'):
            start = (T - timedelta(days=6 if period == 'Last 7 days' else 29)).isoformat()
            end = KEY
        else:
            start, end = '', KEY
        filtered = [row for row in rows if start <= row[0] <= end
                    and (selected is None or row[1] == selected)
                    and (not query or query in (row[1] + ' ' + row[2]).casefold())]
        st.html(f'<div class="section-title"><h2>Completed records</h2><span>{len(filtered)} of {len(rows)} entries</span></div>')
        if not filtered:
            st.info('No completed habits match these filters.')
            return

        # The existing theme tokens and motion preferences also apply to this table.
        body = ''.join(
            f'<tr><td>{E(date.fromisoformat(day).strftime("%d %b %Y"))}</td>'
            f'<td><strong>{E(name)}</strong><small>{E(category)}</small></td>'
            '<td><span class="streak">✓ Completed</span></td></tr>'
            for day, name, category in filtered
        )
        st.html('<div class="history-scroll" role="region" aria-label="Completed habit history" tabindex="0">'
                '<table class="history-table"><thead><tr><th scope="col">Date</th>'
                '<th scope="col">Habit</th><th scope="col">Status</th></tr></thead>'
                f'<tbody>{body}</tbody></table></div>')
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['date', 'habit', 'category', 'status'])
        def safe_csv(value):
            # Prevent spreadsheet formula interpretation of user-entered names.
            return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\\t', '\\r', '\\n')) else value
        writer.writerows((day, safe_csv(name), safe_csv(category), 'Completed')
                         for day, name, category in filtered)
        st.download_button('↓ Download CSV', data=output.getvalue().encode('utf-8-sig'),
                           file_name='habit_history_preview.csv', mime='text/csv',
                           key='download_history', use_container_width=True)
        st.caption('Updates automatically when local habits are marked done. Live history will use the team’s habits tab after integration.')


st.html('<div class="mode-note"><span class="status-dot"></span>' + ('Sample data · Session only' if S.sample else 'Local data · Session only') + '</div>')
if S.page == 'Overview':
    heading('Your daily overview','Track routines, stay consistent and keep spending in view.')
    st.html(f'''<div class="hero"><div><div class="hero-note">Today’s progress</div><h2>{done} of {count} habits completed</h2><p>{'All done for today. Enjoy your progress!' if count and done==count else 'Your routine is in progress.'}</p><div class="hero-progress"><div style="--progress:{rate}%"></div></div><span>{rate}% of today’s routine</span></div><div class="ring" style="--p:{rate}%"><div><b>{rate}%</b><small>Completed</small></div></div></div>''')
    c1,c2,c3 = st.columns(3, gap="medium")
    with c1: stat('Current best streak',f'{max((streak(h["days"],T) for h in S.habits),default=0)} days','Across your habits','↗')
    with c2: stat('Missed yesterday',len(missed),'Habits to revisit today','◷')
    with c3: stat('Monthly spending',f'${spent:,.2f}','Local demo · SGD','$')
    left,right = st.columns([1.5,1], gap="large")
    with left:
        st.html('<div class="section-title"><h2>Today’s habits</h2><span>'+str(done)+' of '+str(count)+' completed</span></div>'); habit_rows()
    with right:
        with st.container(key='panel_week', border=False):
            st.subheader('Last 7 days'); weekly_chart()
        with st.container(key='panel_coach', border=False):
            st.subheader('Routine check-in')
            if missed: st.write('Yesterday was missed for ' + ', '.join(h['name'] for h in missed) + '. Try one small step today.')
            else: st.write('No missed daily habits yesterday.')
            st.caption('Computed locally, not an AI response or a sent reminder.')
            st.button('Open AI coach',use_container_width=True,on_click=lambda: S.update(page='AI coach'))
elif S.page == 'My habits':
    heading('My routines','Create daily habits and track your consistency.')
    a,b=st.columns([1.5,1], gap="large")
    with a:
        st.subheader('Your habit list'); habit_rows()
    with b:
        st.subheader('Create a habit'); add_habit()
        with st.container(key='panel_activity', border=False):
            st.subheader('Weekly activity'); weekly_chart()
    habit_history()
elif S.page == 'Finance':
    heading('Financial overview','Track expenses and review your monthly budget in SGD.')
    a,b,c=st.columns(3, gap="medium")
    with a: stat('This month',f'${spent:,.2f}','Recorded expenses','$')
    with b: stat('Monthly budget',f'${S.budget:,.2f}','Editable in Settings','◎')
    with c: stat('Budget remaining',f'${Decimal(str(S.budget))-spent:,.2f}','Budget minus spending','↗')
    left,right=st.columns([1.4,1], gap="large")
    with left:
        st.subheader('Recent transactions')
        for e in sorted(S.expenses,key=lambda e:e['date'],reverse=True):
            with st.container(key='txn_'+e['id'], border=False):
                x,y,z=st.columns([4,2,2],gap='small',vertical_alignment='center')
                with x: st.html(f'<b>{E(e["description"])}</b><div class="muted">{E(e["category"])} · {E(e["date"])}</div>')
                with y: st.write(f'${Decimal(e["amount"]):.2f}')
                with z:
                    if st.button('Delete',key='del_'+e['id']): S.confirm_delete=e['id']
                if S.confirm_delete == e['id']:
                    st.warning(f'Confirm deleting {e["description"]} (${e["amount"]})?')
                    u,v=st.columns(2)
                    with u:
                        if st.button('Confirm',key='yes_'+e['id']): S.expenses=[x for x in S.expenses if x['id']!=e['id']]; S.confirm_delete=None; st.rerun()
                    with v:
                        if st.button('Cancel',key='no_'+e['id']): S.confirm_delete=None; st.rerun()
        if not S.expenses: st.info('No expenses recorded.')
    with right:
        st.subheader('Record expense')
        with st.form('expense',clear_on_submit=True):
            desc=st.text_input('Description',max_chars=100)
            amount=st.number_input('Amount (SGD)',min_value=0.01,max_value=100000.0,value=1.0,step=0.50)
            cat=st.selectbox('Category',['Food','Transport','Education','Shopping','Bills','Other'])
            day=st.date_input('Date',value=T,max_value=T)
            if st.form_submit_button('Record expense',type='primary'):
                if not desc.strip(): st.warning('Enter a description.')
                else: S.expenses.append(dict(id=uuid.uuid4().hex,date=day.isoformat(),description=desc.strip(),category=cat,amount=f'{amount:.2f}')); st.rerun()
elif S.page == 'AI coach':
    heading('HabitFlow assistant','Ask about your routines, streaks and spending in one conversation.')
    if not S.webhook:
        st.info('Live AI is not connected. Try the local preview or configure the n8n production Chat Trigger URL in Settings.')
        for m in S.chat:
            with st.chat_message(m['role']): st.write(m['text'])
        if prompt:=st.chat_input('Ask about habits or spending (local preview)'):
            S.chat.append(dict(role='user',text=prompt))
            p=prompt.lower()
            if any(word in p for word in ['log','spent','add','record','delete','mark','paid']): reply='Local preview cannot change records from chat. Use the habit or finance page, or connect the live n8n agent.'
            elif any(word in p for word in ['habit','routine','streak','progress']) and any(word in p for word in ['spend','spending','budget','finance']): reply=f'Local demo: {done}/{count} habits completed today; ${spent:.2f} recorded this month.'
            elif any(word in p for word in ['habit','routine','streak','progress']): reply=f'Local demo: {done}/{count} completed today. ' + '; '.join(f'{h["name"]}: {streak(h["days"],T)} day streak' for h in S.habits)
            elif any(word in p for word in ['spend','budget','finance','expense']): reply=f'Local demo: ${spent:.2f} recorded in {T.strftime("%B %Y")}. Budget: ${S.budget:.2f}.'
            else: reply='Local preview supports basic habit progress and monthly spending questions. Live AI requires your n8n workflow.'
            S.chat.append(dict(role='assistant',text=reply)); st.rerun()
    else:
        st.warning('Live chat uses Google Sheets via n8n. The other dashboard pages are still local previews; changes do not sync.')
        endpoint=json.dumps(S.webhook).replace('<','\\u003c')
        components.html(f'''<link href="https://cdn.jsdelivr.net/npm/@n8n/chat/dist/style.css" rel="stylesheet"><style>html,body,#n8n-chat{{width:100%;height:100%;margin:0}}:root{{--chat--color-primary:{accent};--chat--color-primary-shade-50:{accent};--chat--color-secondary:{deep};--chat--header--background:{deep};--chat--header--color:#fff;--chat--color-light:{bg};--chat--color-white:{surface};--chat--color-dark:{ink};--chat--message--bot--background:{surface};--chat--message--bot--color:{ink};--chat--message--user--background:{accent};--chat--message--user--color:{on_accent};--chat--body--background:{bg};--chat--footer--background:{surface};--chat--textarea--background:{surface};--chat--textarea--color:{ink};--chat--input--send--button--color:{accent};--chat--input--send--button--background:{surface};--chat--border-radius:14px;}}</style><div id="n8n-chat">Loading n8n chat…</div><script type="module">try {{ const {{createChat}}=await import('https://cdn.jsdelivr.net/npm/@n8n/chat/dist/chat.bundle.es.js'); createChat({{webhookUrl:{endpoint},target:'#n8n-chat',mode:'fullscreen',initialMessages:['Hi! Ask me about your habits or spending.']}}); }} catch(e) {{document.getElementById('n8n-chat').textContent='Could not load chat. Check network and n8n configuration.';}}</script>''',height=640,scrolling=False)
else:
    heading('Preferences','Manage your appearance, budget and workflow connection.')
    with st.container(key='panel_appearance', border=False):
        st.subheader('Appearance')
        st.caption('Select a colour theme and switch the animated gradient on or off in the sidebar.')
        st.html(f'<div class="theme-samples">'+''.join(f'<span style="background:{c}"></span>' for c in [bg,ink,accent,bright,light,deep])+'</div>')
    with st.form('integration'):
        st.subheader('n8n integration')
        url=st.text_input('Production Chat Trigger URL',value=S.webhook,placeholder='https://your-n8n-host/webhook/.../chat')
        st.caption('Ask your teammate to publish the Hub in embedded mode and allow the exact site origin. No API keys needed in the frontend.')
        if st.form_submit_button('Save chat connection',type='primary'):
            if url.strip() and not valid_webhook(url.strip()): st.error('Use an HTTPS production /webhook/.../chat URL, not a test webhook.')
            else: S.webhook=url.strip(); st.success('Configuration saved for this session. Test it in AI coach.')
    with st.form('budget'):
        budget=st.number_input('Monthly demo budget (SGD)',min_value=0.0,max_value=1000000.0,value=float(S.budget),step=10.0)
        if st.form_submit_button('Save budget'): S.budget=budget; st.success('Budget saved locally.')
    with st.expander('Reset local demo'):
        st.caption('This only changes session data. No Google Sheets records are touched.')
        if st.button('Start with empty local data'):
            S.habits=[]; S.expenses=[]; S.chat=[]; S.sample=False; S.confirm_delete=None; st.rerun()
        if st.button('Restore sample data'):
            S.habits,S.expenses=seed(T); S.chat=[]; S.sample=True; S.confirm_delete=None; st.rerun()
