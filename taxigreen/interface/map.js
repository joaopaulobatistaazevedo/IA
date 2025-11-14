// ============================================
// CONFIGURAÇÃO INICIAL DO MAPA
// ============================================

const map = L.map('map', {
    zoomControl: true,
    attributionControl: true
}).setView([41.5505, -8.4200], 13);

// Camada base do mapa com melhor contraste
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 19,
    minZoom: 11
}).addTo(map);

// ============================================
// DEFINIÇÃO DE ÍCONES
// ============================================

const iconEV = L.icon({
    iconUrl: 'https://cdn-icons-png.flaticon.com/512/3448/3448339.png',
    iconSize: [44, 44],
    iconAnchor: [22, 44],
    popupAnchor: [0, -44],
    className: 'vehicle-icon'
});

const iconICE = L.icon({
    iconUrl: 'https://cdn-icons-png.flaticon.com/512/2736/2736700.png',
    iconSize: [44, 44],
    iconAnchor: [22, 44],
    popupAnchor: [0, -44],
    className: 'vehicle-icon'
});

const iconCharger = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/10478/10478202.png",
    iconSize: [36, 36],
    iconAnchor: [18, 36],
    popupAnchor: [0, -36]
});

const iconFuel = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/1364/1364830.png",
    iconSize: [36, 36],
    iconAnchor: [18, 36],
    popupAnchor: [0, -36]
});

// ============================================
// VARIÁVEIS GLOBAIS
// ============================================

let vehicleMarkers = {};
let nodeMarkers = [];
let edgeLayers = [];
let pathLayer = null;

// ============================================
// CARREGAR E RENDERIZAR GRAFO
// ============================================

function loadGraph() {
    fetch('/data/graph.json')
        .then(response => response.json())
        .then(data => {
            // Renderizar arestas (rotas)
            data.edges.forEach(edge => {
                const nodeA = data.nodes.find(n => n.id === edge.from);
                const nodeB = data.nodes.find(n => n.id === edge.to);
                
                if (nodeA && nodeB) {
                    const line = L.polyline(
                        [[nodeA.lat, nodeA.lon], [nodeB.lat, nodeB.lon]],
                        {
                            color: '#6b7280',
                            weight: 4,
                            opacity: 0.6,
                            smoothFactor: 1
                        }
                    ).addTo(map);
                    
                    edgeLayers.push(line);
                }
            });

            // Renderizar nós (separando por tipo)
            data.nodes.forEach(node => {
                // Verificar se é estação de recarga ou posto de combustível
                if (node.charger) {
                    // Estação de recarga - usar ícone de carregador
                    const marker = L.marker([node.lat, node.lon], { icon: iconCharger })
                        .bindPopup(`
                            <b>${node.name}</b><br>
                            ⚡ Estação de recarga<br>
                            <span style="color: #6b7280;">Nó ${node.id}</span>
                        `)
                        .addTo(map);
                    nodeMarkers.push(marker);
                    
                } else if (node.fuel) {
                    // Posto de combustível - usar ícone de bomba
                    const marker = L.marker([node.lat, node.lon], { icon: iconFuel })
                        .bindPopup(`
                            <b>${node.name}</b><br>
                            ⛽ Posto de combustível<br>
                            <span style="color: #6b7280;">Nó ${node.id}</span>
                        `)
                        .addTo(map);
                    nodeMarkers.push(marker);
                    
                } else {
                    // Nó normal - usar círculo azul
                    const marker = L.circleMarker([node.lat, node.lon], {
                        radius: 10,
                        fillColor: '#3b82f6',
                        color: '#ffffff',
                        weight: 3,
                        opacity: 1,
                        fillOpacity: 0.9
                    }).bindPopup(`
                        <b>${node.name}</b><br>
                        <span style="color: #6b7280;">Nó ${node.id}</span>
                    `)
                    .addTo(map);
                    
                    nodeMarkers.push(marker);
                }
            });
            
            console.log(`✓ Grafo carregado: ${data.nodes.length} nós, ${data.edges.length} arestas`);
        })
        .catch(error => {
            console.error('Erro ao carregar grafo:', error);
        });
}

// ============================================
// ATUALIZAR VEÍCULOS E ROTAS
// ============================================

// ============================================
// SISTEMA DE MOVIMENTO NÓ A NÓ
// ============================================

let activeRoutes = {};   // rota do veículo {id: [[lat,lon], ...]}
let routeIndex = {};     // nó atual
let movementT = {};       // progresso na interpolação (0..1)
let movementSpeed = 0.2; // velocidade de interpolação

function interpolatePosition(a, b, t) {
    return [
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t
    ];
}

function updateVehicles() {
    fetch('/data/vehicles.json?t=' + Date.now())
        .then(response => response.json())
        .then(vehicles => {

            vehicles.forEach(vehicle => {

                const icon = (vehicle.type === 'EV') ? iconEV : iconICE;
                const typeLabel = (vehicle.type === 'EV') ? "Elétrico" : "Combustão";
                const batteryIcon = (vehicle.type === 'EV') ? "🔋" : "⛽";

                // =============================
                // 1) REGISTAR NOVA ROTA DO JSON
                // =============================
                if (vehicle.route && vehicle.route.length > 0) {

                    const formattedRoute = vehicle.route.map(p => [p.lat, p.lon]);

                    // Guardar rota se for nova OU se antes não existia
                    if (!activeRoutes[vehicle.id] ||
                        JSON.stringify(activeRoutes[vehicle.id]) !== JSON.stringify(formattedRoute)) {

                        activeRoutes[vehicle.id] = formattedRoute;
                        routeIndex[vehicle.id] = 0;
                        movementT[vehicle.id] = 0;

                        // Reposicionar veículo no primeiro ponto da rota
                        if (!vehicleMarkers[vehicle.id]) {
                            vehicleMarkers[vehicle.id] = L.marker(formattedRoute[0], { icon }).addTo(map);
                        } else {
                            vehicleMarkers[vehicle.id].setLatLng(formattedRoute[0]);
                        }
                    }
                }

                // =============================
                // 2) CRIAR MARCADOR SE NÃO EXISTE
                // =============================
                if (!vehicleMarkers[vehicle.id]) {
                    vehicleMarkers[vehicle.id] = L.marker([vehicle.lat, vehicle.lon], { icon }).addTo(map);
                    routeIndex[vehicle.id] = 0;
                    movementT[vehicle.id] = 0;
                }

                const marker = vehicleMarkers[vehicle.id];

                // =============================
                // 3) MOVER NÓ A NÓ
                // =============================
                const route = activeRoutes[vehicle.id];

                if (route && route.length >= 2) {

                    const i = routeIndex[vehicle.id];

                    if (i < route.length - 1) {

                        const from = route[i];
                        const to   = route[i + 1];

                        // Interpolação suave entre nós
                        movementT[vehicle.id] += movementSpeed;

                        if (movementT[vehicle.id] >= 1) {
                            // Chegou ao próximo nó
                            routeIndex[vehicle.id]++;
                            movementT[vehicle.id] = 0;

                            marker.setLatLng(to);
                        } else {
                            const pos = interpolatePosition(from, to, movementT[vehicle.id]);
                            marker.setLatLng(pos);
                        }
                    }
                }

                // =============================
                // 4) ATUALIZAR POPUP
                // =============================
                marker.bindPopup(`
                    <b>Táxi ${vehicle.id}</b><br>
                    🚗 ${typeLabel}<br>
                    ${batteryIcon} ${vehicle.battery.toFixed(1)}%<br>
                    Estado: <b>${vehicle.state}</b>
                `);
            });

        })
        .catch(err => console.error("Erro ao atualizar veículos:", err));
}


let requestPathLayers = [];

function updatePath() {
    fetch('/data/path.json?t=' + Date.now())
        .then(response => response.json())
        .then(coords => {

            // Remover polylines anteriores
            requestPathLayers.forEach(layer => map.removeLayer(layer));
            requestPathLayers = [];

            if (!coords || coords.length < 2)
                return;

            // Criar polylines nó a nó
            for (let i = 0; i < coords.length - 1; i++) {
                const A = coords[i];
                const B = coords[i + 1];

                const segment = L.polyline(
                    [[A.lat, A.lon], [B.lat, B.lon]],
                    {
                        color: "#111111",
                        weight: 7,
                        opacity: 1.0,
                        lineCap: 'round',
                        lineJoin: 'round'
                    }
                )
                .addTo(map)
                .bringToFront();

                requestPathLayers.push(segment);
            }
        })
        .catch(error => console.error("Erro ao atualizar rota:", error));
}


function updateMap() {
    updateVehicles();
    updatePath();
}

// ============================================
// INICIALIZAÇÃO
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    loadGraph();
    updateMap();

    // Atualização rápida (20 FPS)
    setInterval(updateVehicles, 50);

    // Atualizar apenas a rota 1x por segundo
    setInterval(updatePath, 1000);
});