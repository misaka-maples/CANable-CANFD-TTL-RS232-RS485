"""Check the isolated Rev B build. Run python verify.py (Python 3.10+).

A standard-library check of released data, not a replacement for EDA DRC.
"""
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FAB = ROOT / 'fab'
REPORT = ROOT / 'validation'
OMIT = set('K1 K2 K3 K4 TP1 R48 R49 R50 R51 R52 R53 X3 C51 C52'.split())


def load(name):
    return json.loads((REPORT / name).read_bytes())


def table(name):
    with (FAB / name).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def check_files():
    for line in (ROOT / 'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        digest, name = line.split('  ', 1)
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    drc = load('pcb-drc.json')
    assert drc['state'] == 'passed' and not drc['violations']
    assert drc['failedItems'] == drc['totalCount'] == 0
    assert load('ratlines.json') == {'items': [], 'hasMore': False, 'total': 0}
    warnings = load('schematic-erc.json')
    assert [(x['type'], x['rule']) for x in warnings] == [('warn', 'ATTRMATCHCODE')]
    print('SHA-256 OK; saved PCB DRC clean, no ratlines; 1 ERC catalog warning group')


def check_assembly(pins):
    bom, cpl = table('BOM.csv'), table('CPL.csv')
    fitted = set()
    for item in bom:
        names = item['Designator'].split(',')
        assert len(names) == len(set(names)) == int(item['Quantity'])
        assert not fitted.intersection(names) and re.fullmatch(r'C\d+', item['LCSC Part #'])
        fitted.update(names)
    assert len(cpl) == len(fitted) == 88
    assert {item['Designator'] for item in cpl} == fitted == set(pins) - OMIT
    assert {item['Designator'] for item in table('Not_fitted.csv')} == OMIT
    bottom = {x['Designator'] for x in cpl if x['Layer'] == 'Bottom'}
    assert bottom == set('C56 C57 C58 D15 D17 SW1 SW2 SW4 R40 R45 R54'.split())
    print(f'BOM/CPL: {len(bom)} rows, {len(fitted)} fitted ({len(bottom)} bottom)')


def check_nets(pins):
    expected = {
        'CN7': 'CANL CANH 485A 485B RX_R TX_R AGND RX_T TX_T GND',
        'SW1': 'TTL_RX TTL_TX TX_T RX_T', 'SW2': '232_RX 232_TX TX_R RX_R',
        'SW3': 'FA FB BB BA', 'SW4': 'CAN_RT RT_B 485A CANH',
        'R40': 'RT_B 485B', 'R45': 'CAN_RT CANL', 'R54': 'OR_485 A5V',
        'R41': 'AGND BB', 'R42': 'BA A5V', 'F2': 'FB 485B', 'F3': 'FA 485A',
        'D15': 'USB_HOST_DM USB_HOST_DP GND', 'D16': 'RX_R TX_R AGND',
        'D17': '485B 485A AGND', 'TP1': 'VCC SWDIO SWCLK GND',
        'U37': 'GND 5V AGND A5V', 'R55': 'A5V AGND', 'R56': 'A5V AGND',
        'C56': 'VCC GND', 'C57': 'VCC GND', 'C58': 'VCC GND',
    }
    for ref, labels in expected.items():
        assert pins[ref] == {str(i): n for i, n in enumerate(labels.split(), 1)}, ref
    assert pins['U5']['37'] == 'SWDIO' and pins['U5']['38'] == 'SWCLK'
    assert pins['U5']['45'] == 'CAN_RX' and pins['U5']['46'] == 'CAN_TX'
    ipc = {}
    for row in (REPORT / 'RevB.356a').read_text(encoding='utf8').splitlines():
        if not row.startswith(('317', '327')):
            continue
        net, ref, num = row[3:20].strip(), row[20:26].strip(), row[27:31].strip()
        if ref != 'VIA' and net != 'N/C':
            assert ipc.setdefault((ref, num), net) == net
    flat = {(r, p): n for r, mapping in pins.items() for p, n in mapping.items()}
    assert flat == ipc, (flat.items() ^ ipc.items())
    print(f'IPC-D-356A: {len(flat)} pin keys, {len(set(flat.values()))} nets OK')


def check_fab():
    with ZipFile(FAB / 'Gerber.zip') as z:
        assert z.testzip() is None
        files = {Path(s).suffix: s for s in z.namelist()}
        assert sum(s.endswith('.DRL') for s in z.namelist()) == 2
        for suffix in 'GTL GBL GTS GBS GTO GBO GKO GTP GBP'.split():
            data = z.read(files['.' + suffix])
            assert b'%MOMM*%' in data and b'M02*' in data
            if suffix in ('GTP', 'GBP'):
                count = data.count(b'G36*') + data.count(b'D03*')
                assert count == (303 if suffix == 'GTP' else 30), (suffix, count)
    print('Gerber: both sides, outline, PTH + NPTH, 303 + 30 paste apertures')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python without -O')
    check_files()
    netlist = load('pins.json')
    check_assembly(netlist)
    check_nets(netlist)
    check_fab()
