import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './App.css'
import { useState, useEffect, useRef, useCallback } from "react";


const API = "http://127.0.0.1:8000/api";
const WS_URL = "ws://127.0.0.1:8000/ws/fleet/";


const SEVERITY_COLOR = {
  LOW: { 
    bg: "#EAF3DE", 
    text: "#3B6D11", 
    border: "#639922" 
  },
  MEDIUM: { 
    bg: "#FAEEDA", 
    text: "#854F0B", 
    border: "#BA7517" 
  },
  CRITICAL: { 
    bg: "#FCEBEB", 
    text: "#A32D2D", 
    border: "#E24B4A" 
  },
};


const EVENT_ICONS = {
  DROWSINESS: "DRWS",
  SPEEDING: "SPED",
  HARSH_BRAKING: "BRKE",
  COLLISION_WARNING: "COLL",
};


function Badge({ severity }) {
  const c = SEVERITY_COLOR[severity] || SEVERITY_COLOR.LOW;
  return (
    <span style={{
      background: c.bg, color: c.text,
      border: `1px solid ${c.border}`,
      borderRadius: 6, padding: "2px 8px",
      fontSize: 11, fontWeight: 500, letterSpacing: "0.04em",
    }}>
      {severity}
    </span>
  );
}


function StatCard({ label, value, accent }) {
  return (
    <div className="stat-card" >
      <div className="stat-card-label">{label}</div>
      <div className="stat-card-value" 
        style={{ color: accent || "#ffffff" }}>{value}</div>
    </div>
  );
}


function App() {
  const [vehicles, setVehicles] = useState({});
  const [events, setEvents] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState({ severity: "", type: "", search: "" });
  const [wsStatus, setWsStatus] = useState("connecting");
  const mapRef = useRef(null);
  const leafletMap = useRef(null);
  const markers = useRef({});
  const wsRef = useRef(null);
  const eventsRef = useRef([]);


  useEffect(() => {
    fetch(`${API}/event/get/`)
      .then(r => r.json())
      .then(data => {
        const sorted = (data.results || data).slice(0, 100);
        setEvents(sorted);
        eventsRef.current = sorted;
      })
      .catch(() => {});
  }, []);


  useEffect(() => {
    if (leafletMap.current || !mapRef.current) return;
    
    const L = window.L;
    if (!L) return;
    
    const map = L.map(mapRef.current, {
      center: [43.2565, 76.9286],
      zoom: 12,
      zoomControl: true,
    });
  
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap",
    }).addTo(map);
  
    leafletMap.current = map;
  }, []);


  useEffect(() => {
    function connect() {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;
  
      ws.onopen = () => setWsStatus("connected");
      ws.onclose = () => {
        setWsStatus("reconnecting");
        setTimeout(connect, 3000);
      };
      ws.onerror = () => setWsStatus("error");
  
      ws.onmessage = (e) => {
        const msg = JSON.parse(e.data);
  
        if (msg.type === "snapshot") {
          const map = {};
          msg.vehicles.forEach(v => { map[v.vehicle_id] = v; });
          setVehicles(map);
          msg.vehicles.forEach(v => updateMarker(v));
        }
  
        if (msg.type === "gps") {
          setVehicles(prev => ({ ...prev, [msg.vehicle_id]: msg }));
          updateMarker(msg);
        }
  
        if (msg.type === "event") {
          const newEvent = msg;
          eventsRef.current = [newEvent, ...eventsRef.current].slice(0, 200);
          setEvents([...eventsRef.current]);
        }
      };
    }
    connect();
    return () => wsRef.current?.close();
  }, []);


  const updateMarker = useCallback((v) => {
    const L = window.L;
    const map = leafletMap.current;
    if (!L || !map) return;

    const color = v.is_online === false ? "#888" : "#185FA5";
    const icon = L.divIcon({
      className:"custom-leaflet-icon",
      html: `
      <div class="vehicle-marker" style="
      background: ${color}; 
      transform: rotate(${v.heading || 0}deg);">▲</div>`,
      iconSize: [28, 28],
      iconAnchor: [14, 14],
    });

    if (markers.current[v.vehicle_id]) {
      markers.current[v.vehicle_id]
        .setLatLng([v.lat, v.lng])
        .setIcon(icon);
    } else {
      const marker = L.marker([v.lat, v.lng], { icon })
        .addTo(map)
        .on("click", () => setSelected(v.vehicle_id));
      markers.current[v.vehicle_id] = marker;
    }
  }, []);


  const filteredEvents = events.filter(ev => {
    if(filter.severity && ev.severity !== filter.severity) return false;
    if(filter.type && ev.event_type !== filter.type) return false;
    if(filter.search) {
      const q = filter.search.toLowerCase();
      if(!ev.license_plate?.toLowerCase().includes(q) &&
          !ev.driver?.toLowerCase().includes(q) &&
          !ev.event_type?.toLowerCase().includes(q)) return false;
    }
    return true;
  });


  const onlineCount = Object.values(vehicles).filter(v => v.is_online !== false).length;
  const totalVehicles = Object.keys(vehicles).length;
  const criticalCount = events.filter(e => e.severity === "CRITICAL").length;
  const selectedVehicle = selected ? vehicles[selected] : null;
  const selectedEvents = selected
    ? events.filter(e => e.vehicle_id === selected || e.vehicle === selected).slice(0, 5)
    : [];

  const exportCSV = () => {
    const rows = [
      ["vehicle", "event_type", "severity", "lat", "lng", "timestamp"],
      ...filteredEvents.map(e => [
        e.license_plate || e.vehicle, e.event_type, e.severity,
        e.lat, e.lng, e.timestamp,
      ]),
    ];
    const csv = rows.map(r => r.join(",")).join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = "events.csv";
    a.click();
  };

  const wsColors = { connected: "#639922", connecting: "#ba7517", reconnecting: "#ba7517", error: "#e24b4a" };


  return (
  <>
    <div className="app-container">
      {/* Header */}
      <header className="header">
        <div className="logo-container">
          <div className="logo-icon"><i class="fa-solid fa-car"></i></div>
          <div>
            <div className="logo-title">Fleet Monitor</div>
            <div className="logo-subtitle">Real-time tracking</div>
          </div>
        </div>
        <div className="ws-status">
          <div 
            className="ws-dot" 
            style={{ background: wsColors[wsStatus] || "#888" }} 
          />
          {wsStatus}
        </div>
      </header>

      {/* Stats Row */}
      <div className="stats-row">
        <StatCard label="Online" value={onlineCount} accent="#185FA5" />
        <StatCard label="Total number of cars" value={totalVehicles} />
        <StatCard label="CRITICAL for today" value={criticalCount} accent="#A32D2D" />
        <StatCard label="Total Events" value={events.length} />
      </div>

      {/* Main Layout */}
      <main className="main-layout">
        {/* Map Section */}
        <div className="map-container">
          <div ref={mapRef} className="map-view" />

          {/* Vehicle Detail Overlay */}
          {selectedVehicle && (
            <div className="vehicle-overlay">
              <div className="overlay-header">
                <div>
                  <div className="overlay-title">{selectedVehicle.license_plate}</div>
                  <div className="overlay-subtitle">{selectedVehicle.driver}</div>
                </div>
                <button className="close-btn" onClick={() => setSelected(null)}>×</button>
              </div>

              <div className="vehicle-metrics">
                <div className="metric-box">
                  <div className="metric-label">Speed</div>
                  <div className="metric-value">{selectedVehicle.speed} km/h</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">Сourse</div>
                  <div className="metric-value">{Math.round(selectedVehicle.heading || 0)}°</div>
                </div>
              </div>

              {selectedEvents.length > 0 && (
                <div className="overlay-events">
                  <div className="overlay-section-title">The Last Events</div>
                  {selectedEvents.map((ev, i) => (
                    <div key={i} className="overlay-event-item">
                      <span className="event-icon">{EVENT_ICONS[ev.event_type]}</span>
                      <span className="event-name">{ev.event_type}</span>
                      <Badge severity={ev.severity} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Events Side Panel */}
        <aside className="events-panel">
          <div className="panel-header">
            <div className="panel-title-row">
              <div className="panel-title">Event log</div>
              <button className="export-btn" onClick={exportCSV}>↓ CSV</button>
            </div>
            
            <input
              className="search-input"
              placeholder="Search by car, driver..."
              value={filter.search}
              onChange={e => setFilter(p => ({ ...p, search: e.target.value }))}
            />
            
            <div className="filter-row">
              <select 
                className="filter-select"
                value={filter.severity} 
                onChange={e => setFilter(p => ({ ...p, severity: e.target.value }))}
              >
                <option value="">All severity</option>
                <option value="LOW">LOW</option>
                <option value="MEDIUM">MEDIUM</option>
                <option value="CRITICAL">CRITICAL</option>
              </select>
              <select 
                className="filter-select"
                value={filter.type} 
                onChange={e => setFilter(p => ({ ...p, type: e.target.value }))}
              >
                <option value="">All types</option>
                {Object.keys(EVENT_ICONS).map(type => (
                  <option key={type} value={type}>{type}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="events-scroll-area">
            {filteredEvents.length === 0 ? (
              <div className="empty-state">No Events</div>
            ) : (
              filteredEvents.map((ev, i) => (
                <div key={i} className={`event-card ${ev.severity === 'CRITICAL' ? 'critical' : ''}`}>
                  <div className="event-card-icon">{EVENT_ICONS[ev.event_type] || "•"}</div>
                  <div className="event-card-content">
                    <div className="event-card-top">
                      <span className="event-type-label">{ev.event_type}</span>
                      <Badge severity={ev.severity} />
                    </div>
                    <div className="event-card-meta">
                      {ev.license_plate || ev.vehicle} • {ev.driver || "No Events"}
                    </div>
                    <div className="event-card-time">
                      {ev.timestamp ? new Date(ev.timestamp).toLocaleTimeString() : ""}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </aside>
      </main>

      <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    </div>
  </>
);
}

export default App
