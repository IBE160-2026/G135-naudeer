from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CATEGORIES = {'tools': 'Verktøy', 'cleaning': 'Rengjøring', 'garden': 'Hage',
              'outdoors': 'Tur og fritid', 'transport': 'Transport',
              'music': 'Musikk og lyd', 'events': 'Fest og arrangement',
              'home': 'Hjem og hobby', 'other': 'Annet'}


def location(latitude, longitude):
    if latitude == longitude == '':
        return None, None
    try:
        lat, lon = Decimal(latitude), Decimal(longitude)
        if not lat.is_finite() or not lon.is_finite() or not (57 <= lat <= 81 and -10 <= lon <= 35):
            raise ValueError()
        # Store only coarse cells: never retain the submitted precise point.
        return tuple(int((value * 10).quantize(Decimal('1'), rounding=ROUND_HALF_UP)) for value in (lat, lon))
    except (InvalidOperation, ValueError):
        raise ValueError('Velg et omtrentlig område på kartet, eller fjern kartplasseringen.')


def map_groups(items):
    groups = {}
    for item in items:
        if item['latitude_tenths'] is None or item['longitude_tenths'] is None:
            continue
        key = (item['latitude_tenths'], item['longitude_tenths'])
        group = groups.setdefault(key, {'lat': key[0] / 10, 'lon': key[1] / 10, 'items': []})
        group['items'].append({'id': item['id'], 'title': item['title'],
                              'area': item['area'], 'daily_price_ore': item['daily_price_ore']})
    return list(groups.values())


def unavailable_items(db, start, end, current):
    """Public availability snapshot, with no loan or participant details.

    The same inclusive boundaries and overdue rule as acceptance apply.
    Pending requests do not reserve; this read never creates a reservation.
    """
    return {row['item_id'] for row in db.execute(
        "SELECT DISTINCT item_id FROM loans WHERE "
        "(state IN ('ACCEPTED','COLLECTED') AND start_date<=? AND end_date>=?) "
        "OR (state='COLLECTED' AND end_date<?)",
        (end, start, current.isoformat()))}


def favorite_ids(db, user_id):
    return {row['item_id'] for row in db.execute(
        'SELECT item_id FROM favorites WHERE user_id=?', (user_id,))} if user_id else set()
