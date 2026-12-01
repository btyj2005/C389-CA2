from datetime import date, timedelta, datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
from urllib.parse import urlsplit


def today_sg():
    return datetime.now(ZoneInfo('Asia/Singapore')).date()


def streak(days, today):
    """An unfinished today does not break yesterday's streak yet."""
    done = set(days)
    cursor = today if today.isoformat() in done else today - timedelta(days=1)
    count = 0
    while cursor.isoformat() in done:
        count += 1
        cursor -= timedelta(days=1)
    return count


def missed_yesterday(habit, today):
    yesterday = today - timedelta(days=1)
    return habit['start'] <= yesterday.isoformat() and yesterday.isoformat() not in habit['days']


def weekly(habits, today):
    rows = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        key = day.isoformat()
        eligible = [h for h in habits if h['start'] <= key]
        rows.append((day.strftime('%a'), sum(key in h['days'] for h in eligible), len(eligible)))
    return rows


def money(expenses, month):
    return sum((Decimal(str(e['amount'])) for e in expenses if e['date'].startswith(month)), Decimal('0'))


def valid_webhook(url):
    try:
        u = urlsplit(url)
        return u.scheme == 'https' and bool(u.hostname) and not u.username and not u.password and not u.fragment and '/webhook/' in u.path and u.path.rstrip('/').endswith('/chat')
    except ValueError:
        return False


def seed(today):
    d = lambda n: (today - timedelta(days=n)).isoformat()
    habits = [dict(id='h1', name='Read 10 pages', category='Learning', start=d(6), days=[d(i) for i in [0,1,2,3,4,6]]),
              dict(id='h2', name='Drink 2L of water', category='Wellness', start=d(6), days=[d(i) for i in [0,1,2,4,5]]),
              dict(id='h3', name='30-minute walk', category='Movement', start=d(6), days=[d(i) for i in [1,2,3,4,5,6]]),
              dict(id='h4', name='Plan tomorrow', category='Productivity', start=d(6), days=[d(i) for i in [2,3,4,6]])]
    expenses = [dict(id='e1', date=d(0), category='Food', description='Lunch', amount='8.50'), dict(id='e2',date=d(0), category='Transport',description='Train ride',amount='2.10'),dict(id='e3',date=d(0),category='Education',description='Notebook',amount='12.00')]
    return habits, expenses
