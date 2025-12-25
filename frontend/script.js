console.log("script.js загружен");
let districtsLayer = null;
let pharmaciesLayer = L.layerGroup();

const layersControl = L.control.layers(null, null, { collapsed: false });

const map = L.map('map', {
    attributionControl: false
}).setView([54.2, 37.6], 9);

layersControl.addTo(map);

function getColor(density) {
    return density > 5 ? '#800026' :
           density > 3 ? '#BD0026' :
           density > 2 ? '#E31A1C' :
           density > 1 ? '#FC4E2A' :
           density > 0.5 ? '#FD8D3C' :
           density > 0.1 ? '#FEB24C' :
           density > 0 ? '#FED976' :
                          '#FFEDA0';
}

function styleDistrict(feature) {
    const d = feature.properties.density || 0;
    return {
        fillColor: getColor(d),
        weight: 1,
        opacity: 1,
        color: '#555',
        fillOpacity: 0.6
    };
}

const legend = L.control({ position: 'bottomleft' });

legend.onAdd = function () {
    const div = L.DomUtil.create('div', 'info legend');
    const grades = [0, 0.1, 0.5, 1, 2, 3, 5];
    const labels = [];

    for (let i = 0; i < grades.length; i++) {
        const from = grades[i];
        const to = grades[i + 1];
        const color = getColor(from + 0.0001);

        labels.push(
            `<div class="legend-item">
                <span class="legend-color" style="background:${color};"></span>
                <span>${from}${to ? '&ndash;' + to : '+'}</span>
             </div>`
        );
    }

    div.innerHTML =
        `<div class="legend-box">
            <b>Аптеки на км²</b>
            ${labels.join('')}
         </div>`;

    return div;
};

legend.addTo(map);

const drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

const drawControl = new L.Control.Draw({
    draw: {
        polygon: true,
        polyline: false,
        rectangle: true,
        circle: false,
        circlemarker: false,
        marker: false
    },
    edit: {
        featureGroup: drawnItems
    }
});
map.addControl(drawControl);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19
}).addTo(map);

L.control
  .attribution({
      position: 'bottomright',
      prefix: ''
  })
  .addAttribution('Данные: © OpenStreetMap contributors')
  .addTo(map);

fetch("/pharmacies/all")
    .then(response => response.json())
    .then(data => {
        console.log("Аптек получено:", data.length);

        data.forEach(p => {
            L.marker([p.lat, p.lon])
                .addTo(pharmaciesLayer)
                .bindPopup(`<b>${p.name}</b>`);
        });

        pharmaciesLayer.addTo(map);

        layersControl.addOverlay(pharmaciesLayer, "Аптеки");
    })
    .catch(err => console.error("Ошибка при запросе /pharmacies/all:", err));

fetch("/districts/heatmap")
    .then(response => response.json())
    .then(data => {
        console.log("Районов получено:", data.features.length);

        districtsLayer = L.geoJSON(data, {
            style: styleDistrict,
            onEachFeature: function (feature, layer) {
                const props = feature.properties;
                const name = props.name;
                const count = props.pharmacies_count;
                const area = props.area_km2;
                const density = props.density;

                layer.bindPopup(
                    `<b>${name}</b><br>` +
                    `Аптек: ${count}<br>` +
                    `Площадь: ${area.toFixed(2)} км²<br>` +
                    `Плотность: ${density.toFixed(2)} аптеки/км²`
                );
            }
        });

        districtsLayer.addTo(map);

        layersControl.addOverlay(districtsLayer, "Тепловая карта районов");
    })
    .catch(err => console.error("Ошибка /districts/heatmap:", err));

map.on("click", function (e) {
    const lat = e.latlng.lat;
    const lon = e.latlng.lng;

    fetch(`/pharmacies/nearest?lat=${lat}&lon=${lon}&limit=5`)
        .then(response => response.json())
        .then(data => {
            console.log("Ближайшие аптеки:", data);

            let html = "<h4>Ближайшие аптеки:</h4>";
            data.forEach(p => {
                html += `<div>${p.name} — ${p.distance.toFixed(1)} м</div>`;
            });

            L.popup()
                .setLatLng([lat, lon])
                .setContent(html)
                .openOn(map);
        })
        .catch(err => console.error("Ошибка при запросе /pharmacies/nearest:", err));
});
function updateAreaFromLayer(layer) {
    const geojson = layer.toGeoJSON();
    const geometry = geojson.geometry;

    fetch("/geometry/area", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(geometry)
    })
        .then(response => response.json())
        .then(data => {
            const m2 = data.area_m2;
            const km2 = data.area_km2;

            const infoDiv = document.getElementById("info");
            infoDiv.innerHTML =
                `Площадь выделенной области:<br>` +
                `${m2.toFixed(0)} м²<br>` +
                `${km2.toFixed(3)} км²`;
        })
        .catch(err => {
            console.error("Ошибка /geometry/area:", err);
            const infoDiv = document.getElementById("info");
            infoDiv.innerHTML = "Ошибка при вычислении площади";
        });
}
map.on(L.Draw.Event.CREATED, function (event) {
    const layer = event.layer;

    drawnItems.clearLayers();
    drawnItems.addLayer(layer);

    updateAreaFromLayer(layer);
});

map.on(L.Draw.Event.EDITED, function (event) {
    const layers = event.layers;

    layers.eachLayer(function (layer) {
        updateAreaFromLayer(layer);
    });
});
map.on(L.Draw.Event.DELETED, function (event) {
    const infoDiv = document.getElementById("info");
    infoDiv.innerHTML = "Нарисуйте полигон, чтобы посчитать площадь";
});