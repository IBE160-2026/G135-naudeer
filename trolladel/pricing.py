import re
from datetime import date
from decimal import Decimal


def daily_price(mode, amount):
    """Store money as integer øre, never binary floating point."""
    if mode == 'free':
        return 0
    if mode != 'rental':
        raise ValueError('Velg gratis utlån eller leie per dag.')
    if not re.fullmatch(r'[0-9]{1,5}([.,][0-9]{1,2})?', amount):
        raise ValueError('Skriv dagspris fra 0,01 til 99 999,99 kr, med høyst to desimaler.')
    price = int(Decimal(amount.replace(',', '.')) * 100)
    if not 1 <= price <= 9_999_999:
        raise ValueError('Dagsprisen må være større enn 0 kr.')
    return price


def quote(start, end, rate):
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
    return {'days': days, 'daily_price_ore': rate, 'total_price_ore': days * rate}


def money(ore):
    return f'{ore // 100:,}'.replace(',', ' ') + f',{ore % 100:02d} kr'
