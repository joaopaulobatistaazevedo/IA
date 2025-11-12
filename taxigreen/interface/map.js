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

function updateVehicles() {
    fetch('/data/vehicles.json?t=' + Date.now())
        .then(response => response.json())
        .then(vehicles => {
            vehicles.forEach(vehicle => {
                const icon = (vehicle.type === 'EV') ? iconEV : iconICE;
                const typeLabel = (vehicle.type === 'EV') ? 'Elétrico' : 'Combustão';
                const batteryIcon = (vehicle.type === 'EV') ? '🔋' : '⛽';
                
                if (vehicleMarkers[vehicle.id]) {
                    // Atualizar posição existente
                    vehicleMarkers[vehicle.id].setLatLng([vehicle.lat, vehicle.lon]);
                    vehicleMarkers[vehicle.id].setPopupContent(`
                        <b>Táxi ${vehicle.id}</b><br>
                        🚗 ${typeLabel}<br>
                        ${batteryIcon} ${vehicle.battery.toFixed(1)}%<br>
                        <span style="color: #6b7280;">Estado: ${vehicle.state}</span>
                    `);
                } else {
                    // Criar novo marcador
                    vehicleMarkers[vehicle.id] = L.marker([vehicle.lat, vehicle.lon], { icon })
                        .bindPopup(`
                            <b>Táxi ${vehicle.id}</b><br>
                            🚗 ${typeLabel}<br>
                            ${batteryIcon} ${vehicle.battery.toFixed(1)}%<br>
                            <span style="color: #6b7280;">Estado: ${vehicle.state}</span>
                        `)
                        .addTo(map);
                }
            });
        })
        .catch(error => {
            console.error('Erro ao atualizar veículos:', error);
        });
}

function updatePath() {
    fetch('/data/path.json?t=' + Date.now())
        .then(response => response.json())
        .then(coords => {
            // Remover rota anterior
            if (pathLayer) {
                map.removeLayer(pathLayer);
                pathLayer = null;
            }
            
            // Adicionar nova rota se existir
            if (coords && coords.length > 1) {
                const latlngs = coords.map(point => [point.lat, point.lon]);
                pathLayer = L.polyline(latlngs, {
                    color: '#1f2937',
                    weight: 7,
                    opacity: 0.9,
                    smoothFactor: 1,
                    lineCap: 'round',
                    lineJoin: 'round'
                }).addTo(map);
                
                // Trazer rota para frente
                pathLayer.bringToFront();
            }
        })
        .catch(error => {
            console.error('Erro ao atualizar rota:', error);
        });
}

function updateMap() {
    updateVehicles();
    updatePath();
}

// ============================================
// INICIALIZAÇÃO
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    // Carregar elementos estáticos
    loadGraph();
    
    // Primeira atualização
    updateMap();
    
    // Atualizar veículos e rotas periodicamente
    setInterval(updateMap, 1000);
});

// Iniciar caso o DOM já esteja carregado
if (document.readyState === 'loading') {
    // ainda não está pronto
} else {
    loadGraph();
    updateMap();
    setInterval(updateMap, 1000);
}