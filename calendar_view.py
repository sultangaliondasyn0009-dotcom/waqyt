"""Presentation-only daily calendar layout; inputs must be tenant-scoped."""

def daily_layout(business, employees, bookings, weekday):
    bookings = [b for b in bookings if b['status'] != 'cancelled']
    staff = [e for e in employees if e['active'] or any(b['employee_id'] == e['id'] for b in bookings)]
    columns = [{'id': e['id'], 'name': e['name'], 'opens': e['opens'], 'closes': e['closes'],
                'working': bool(e['active']) and str(weekday) in e['days'].split(',') and str(weekday) in business['days'].split(',')}
               for e in staff]
    known = {c['id'] for c in columns}
    if not columns or any(b['employee_id'] not in known for b in bookings):
        columns.insert(0, {'id': None, 'name': None, 'opens': business['opens'], 'closes': business['closes'],
                           'working': str(weekday) in business['days'].split(',')})
    start = max(0, min([business['opens']] + [c['opens'] for c in columns] + [b['start_min'] for b in bookings]) // 60 * 60)
    end = min(1440, (max([business['closes']] + [c['closes'] for c in columns] + [b['end_min'] for b in bookings]) + 59) // 60 * 60)
    end = max(start + 60, end)
    for c in columns:
        c['events'] = []
        c['work_start'] = max(business['opens'], c['opens'], start)
        c['work_end'] = min(business['closes'], c['closes'], end)
        c['working'] = c['working'] and c['work_end'] > c['work_start']
    for b in sorted(bookings, key=lambda x: (x['start_min'], x['id'])):
        column = next((c for c in columns if c['id'] == b['employee_id']), None)
        if column is None:
            column = next(c for c in columns if c['id'] is None)
        column['events'].append({'booking': b, 'top': (b['start_min'] - start) * 1.6,
                                 'height': max(22, (b['end_min'] - b['start_min']) * 1.6 - 2)})
    return {'start': start, 'end': end, 'height': (end - start) * 1.6,
            'hours': list(range(start, end, 60)), 'columns': columns}
