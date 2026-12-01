'use strict';
document.querySelectorAll('.map-panel').forEach(panel => {
  let map;
  const status = panel.querySelector('.map-status');
  const latitude = document.getElementById('latitude');
  const longitude = document.getElementById('longitude');
  let selected;
  const clear = panel.querySelector('.clear-map');
  if (clear) clear.addEventListener('click', () => {
    latitude.value = longitude.value = '';
    if (selected) selected.remove();
    selected = null;
    status.textContent = 'Kartplasseringen er fjernet. Lagre gjenstanden for å beholde endringen.';
  });
  panel.addEventListener('toggle', () => {
    if (!panel.open) return;
    if (map) { map.invalidateSize(); return; }
    if (!window.L) { status.textContent = 'Kartet kunne ikke starte. Listen og områdesøk fungerer fortsatt.'; return; }
    map = L.map(panel.querySelector('.map-canvas'), {scrollWheelZoom: false}).setView([65, 14], 4);
    const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 12, referrerPolicy: 'origin',
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    tiles.on('tileerror', () => { status.textContent = 'Noen kartbilder kunne ikke lastes. Bruk listen og områdesøket, eller prøv igjen senere.'; });
    if (panel.dataset.mapMode === 'pick') {
      const show = (lat, lon) => {
        if (selected) selected.remove();
        selected = L.circleMarker([lat, lon], {radius: 12, color: '#234c39'}).addTo(map);
      };
      if (latitude.value && longitude.value) {
        show(Number(latitude.value), Number(longitude.value));
        map.setView([Number(latitude.value), Number(longitude.value)], 9);
      } else map.setView([63.4, 10.3], 8);
      const choose = point => {
        const lat = Math.round(point.lat * 10) / 10;
        const lon = Math.round(point.lng * 10) / 10;
        if (lat < 57 || lat > 81 || lon < -10 || lon > 35) {
          status.textContent = 'Velg et område innenfor kartdekningen for Norge.'; return;
        }
        latitude.value = lat.toFixed(1); longitude.value = lon.toFixed(1);
        show(lat, lon);
        status.textContent = 'Omtrentlig område valgt. Lagre gjenstanden for å beholde det.';
      };
      map.on('click', event => choose(event.latlng));
      panel.querySelector('.choose-map-center').addEventListener('click', () => choose(map.getCenter()));
      panel.querySelector('.whole-country').addEventListener('click', () => map.setView([65,14],4));
    } else {
      const groups = JSON.parse(panel.dataset.groups);
      status.textContent = groups.length ? `${groups.length} omtrentlige kartområder. Klikk en markør for treff.` : 'Ingen av disse treffene har kartplassering ennå. De finnes fortsatt i listen.';
      groups.forEach(group => {
        const popup = document.createElement('div');
        const heading = document.createElement('strong');
        heading.textContent = `${group.items.length} ting i området`;
        popup.append(heading);
        group.items.forEach(item => {
          const row = document.createElement('p');
          const link = document.createElement('a');
          link.href = `/items/${item.id}`;
          const search = new URLSearchParams(window.location.search);
          if (search.get('start_date') && search.get('end_date')) {
            const dates = new URLSearchParams({start_date: search.get('start_date'), end_date: search.get('end_date')});
            link.href += `?${dates}`;
          }
          link.textContent = `${item.title} · ${item.daily_price_ore ? (item.daily_price_ore / 100).toLocaleString('nb-NO') + ' kr/dag' : 'Gratis'}`;
          row.append(link); popup.append(row);
        });
        const label = document.createElement('span'); label.textContent = group.items.length;
        L.marker([group.lat, group.lon], {title: `${group.items.length} ting i omtrentlige område`,
          icon: L.divIcon({className:'map-count', html:label, iconSize:[40,40]})}).addTo(map).bindPopup(popup);
      });
      if (groups.length) map.fitBounds(groups.map(group => [group.lat,group.lon]), {padding:[30,30], maxZoom:9});
    }
  });
});
