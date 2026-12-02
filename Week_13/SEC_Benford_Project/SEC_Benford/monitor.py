"""SEC filing-level Benford monitor. Run with --demo or --live."""
import argparse, csv, math, os, re, smtplib, ssl, time, xml.etree.ElementTree as ET
from datetime import date, timedelta, datetime
from zoneinfo import ZoneInfo
from decimal import Decimal, InvalidOperation
from pathlib import Path
from email.message import EmailMessage
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
ARCH = 'https://www.sec.gov/Archives/'
FIELDS = ['company','cik','form','date','path','n','ks','p_value','violation','status']


def index_url(day):
    """Return the quarterly XBRL index URL.

    >>> index_url(date(2026, 11, 30)).endswith('2026/QTR4/xbrl.idx')
    True
    """
    return f'{ARCH}edgar/full-index/{day.year}/QTR{(day.month-1)//3+1}/xbrl.idx'


def parse_index(text, days):
    """Read pipe-delimited XBRL index rows for selected dates.

    >>> parse_index('1|Shop|10-Q|2026-11-29|edgar/data/1/a.txt', {date(2026,11,29)})[0]['company']
    'Shop'
    """
    result = []
    for line in text.splitlines():
        parts = line.strip().split('|')
        if len(parts) != 5 or not parts[0].isdigit():
            continue
        cik, company, form, filed, path = parts
        try:
            if date.fromisoformat(filed) not in days:
                continue
        except ValueError:
            continue
        result.append(dict(cik=cik, company=company, form=form, date=filed, path=path))
    return result


def sec_get(url):
    """Retrieve SEC data with declared identity and conservative pacing.

    >>> sec_get('https://example.com')
    Traceback (most recent call last):
    ...
    ValueError: SEC URL required
    """
    if not url.startswith(('https://www.sec.gov/', 'https://data.sec.gov/')):
        raise ValueError('SEC URL required')
    agent = os.environ.get('SEC_USER_AGENT', '')
    if '@' not in agent:
        raise ValueError('Set SEC_USER_AGENT in .env')
    for attempt in range(3):
        time.sleep(0.25)
        response = requests.get(url, headers={'User-Agent': agent, 'Accept-Encoding':'gzip, deflate'}, timeout=60)
        if response.status_code not in (429, 500, 502, 503, 504):
            response.raise_for_status()
            return response
        time.sleep(2 ** attempt)
    response.raise_for_status()


def filing_sic(cik):
    """Get the SEC submissions SIC for a numeric CIK.

    >>> filing_sic('abc')
    Traceback (most recent call last):
    ...
    ValueError: Invalid CIK
    """
    if not str(cik).isdigit():
        raise ValueError('Invalid CIK')
    return str(sec_get(f'https://data.sec.gov/submissions/CIK{int(cik):010d}.json').json().get('sic',''))


def extract_numbers(xml):
    """Extract finite numeric XBRL facts with context and unit, including custom tags.

    >>> extract_numbers('<x><a contextRef="c" unitRef="u">-120</a><b contextRef="c">text</b></x>')
    [Decimal('-120')]
    """
    root = ET.fromstring(xml)
    out = []
    for fact in root.iter():
        if not ('contextRef' in fact.attrib and 'unitRef' in fact.attrib):
            continue
        if fact.get('{http://www.w3.org/2001/XMLSchema-instance}nil') in ('true','1'):
            continue
        try:
            value = Decimal(''.join(fact.itertext()).strip())
        except InvalidOperation:
            continue
        if value.is_finite():
            out.append(value)
    return out


def filing_numbers(path):
    """Download the filing instance XML listed in the SEC filing detail page.

    >>> filing_numbers('bad')
    Traceback (most recent call last):
    ...
    ValueError: Invalid filing path
    """
    if not re.fullmatch(r'edgar/data/\d+/[\d-]+\.txt', path):
        raise ValueError('Invalid filing path')
    from bs4 import BeautifulSoup
    page = sec_get(ARCH + path[:-4] + '-index.htm').text
    soup = BeautifulSoup(page, 'html.parser')
    candidates = []
    for tr in soup.select('tr'):
        cells = tr.find_all('td')
        if len(cells) >= 4 and ('EX-101.INS' in cells[3].get_text(strip=True) or 'EXTRACTED XBRL INSTANCE' in tr.get_text(' ',strip=True).upper()):
            for a in tr.find_all('a', href=True):
                href = a['href']
                if href.lower().endswith('.xml') and href.startswith('/Archives/'):
                    candidates.append(href)
    if not candidates:
        raise ValueError('No XBRL instance XML listed')
    return extract_numbers(sec_get('https://www.sec.gov' + candidates[0]).content)


def first_digit(value):
    """Return first significant digit; zero/nonfinite values have no digit.

    >>> [first_digit(x) for x in ['-0.0045', '120', '0', 'NaN']]
    [4, 1, None, None]
    """
    d = Decimal(str(value))
    return d.as_tuple().digits[0] if d.is_finite() and d != 0 else None


def benford(numbers, alpha=0.05, simulations=9999):
    """Discrete KS statistic and Monte Carlo null p-value (fixed seed).

    >>> benford([0, 0])['status']
    'insufficient'
    >>> benford([9]*100, simulations=999)['violation']
    True
    """
    import numpy as np
    digits = [d for x in numbers if (d := first_digit(x)) is not None]
    n = len(digits)
    if n < 30:
        return dict(n=n, ks='', p_value='', violation=False, status='insufficient')
    expected = np.log10(1 + 1/np.arange(1,10))
    target = expected.cumsum()
    observed = np.bincount(digits, minlength=10)[1:]/n
    ks = float(np.max(np.abs(observed.cumsum()-target)))
    rng = np.random.default_rng(42)
    simulated = rng.multinomial(n, expected, size=simulations)/n
    null = np.max(np.abs(simulated.cumsum(axis=1)-target),axis=1)
    p = float((1 + np.count_nonzero(null >= ks-1e-12))/(simulations+1))
    return dict(n=n, ks=ks, p_value=p, violation=p<alpha, status='tested')


def append_results(path, rows):
    """Append new filing results only, keyed by filing path.

    >>> import tempfile
    >>> with tempfile.TemporaryDirectory() as d:
    ...     p = Path(d)/'r.csv'; append_results(p,[{'path':'a'}]); append_results(p,[{'path':'a'}]); len(list(csv.DictReader(p.open())))
    1
    """
    path = Path(path)
    seen = saved_paths(path)
    with path.open('a',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS)
        if f.tell() == 0:
            writer.writeheader()
        for row in rows:
            if row['path'] not in seen:
                writer.writerow(row)
                seen.add(row['path'])


def saved_paths(path):
    """Return previously processed filing paths.

    >>> saved_paths(Path('/nonexistent/never.csv'))
    set()
    """
    if not path.exists():
        return set()
    with path.open(newline='',encoding='utf-8') as f:
        return {r['path'] for r in csv.DictReader(f)}


def make_email(rows, errors=(), skipped=0):
    """Build a completion email with flagged companies and error disclosure.

    >>> 'No violations' in make_email([]).get_content()
    True
    """
    msg = EmailMessage()
    msg['Subject'] = 'SEC Benford monitor completion'
    msg['From'] = os.getenv('EMAIL_USERNAME','demo@example.com')
    msg['To'] = os.getenv('EMAIL_TO',msg['From'])
    flags = [r for r in rows if r['violation']]
    body = f'New filings processed: {len(rows)}; previously processed: {skipped}.\n'
    body += '\n'.join(f"{r['company']} ({r['cik']}), {r['form']}, KS={r['ks']:.4f}, p={r['p_value']:.4f}" for r in flags) if flags else 'No violations found among newly tested filings.'
    body += f'\nInsufficient samples: {sum(r["status"]=="insufficient" for r in rows)}.'
    if errors:
        body += '\nRun incomplete; errors:\n' + '\n'.join(errors)
    msg.set_content(body)
    return msg


def send_email(message):
    """Send completion message using SMTP SSL and environment credentials.

    >>> send_email(None)
    Traceback (most recent call last):
    ...
    ValueError: Email message required
    """
    if message is None:
        raise ValueError('Email message required')
    with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','465')),context=ssl.create_default_context(),timeout=30) as smtp:
        smtp.login(os.environ['EMAIL_USERNAME'],os.environ['EMAIL_PASSWORD'])
        smtp.send_message(message)


def run_live():
    """Process today and yesterday (Eastern filing dates); email even on partial failure.

    >>> callable(run_live)
    True
    """
    load_dotenv(ROOT/'.env')
    today = datetime.now(ZoneInfo('America/New_York')).date()
    days = {today, today-timedelta(days=1)}
    rows, errors, skipped = [], [], 0
    output = ROOT/'results.csv'
    seen = saved_paths(output)
    sic_cache = {}
    filings = {}
    for url in sorted({index_url(d) for d in days}):
        try:
            for row in parse_index(sec_get(url).text,days):
                filings[row['path']] = row
        except Exception as exc:
            errors.append(f'Index: {exc}')
    for path,row in filings.items():
        try:
            if path in seen:
                skipped += 1
                continue
            cik = row['cik']
            if cik not in sic_cache:
                sic_cache[cik] = filing_sic(cik)
            if sic_cache[cik] != os.getenv('TARGET_SIC','5411'):
                continue
            result = {**row, **benford(filing_numbers(path))}
            append_results(output,[result]); rows.append(result)
        except Exception as exc:
            errors.append(f'{path}: {exc}')
    message = make_email(rows,errors,skipped)
    print(message.get_content())
    send_email(message)
    if errors:
        raise SystemExit(1)


def demo():
    """Run deterministic synthetic test data without network or email.

    >>> demo()[1]['violation']
    True
    """
    counts = [301,176,125,97,79,67,58,51,46]
    values = [d*100 for d,c in enumerate(counts,1) for _ in range(c)]
    return [dict(company='Synthetic conforming', **benford(values)),dict(company='Synthetic flagged', **benford([900]*100))]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true')
    parser.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    if args.live:
        run_live()
    else:
        print(demo())
