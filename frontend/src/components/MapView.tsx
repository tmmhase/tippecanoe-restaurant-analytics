import { useEffect, useState } from 'react';
import dynamic from 'next/dynamic';
import type { Hotspot, Restaurant } from '@/lib/api';

const MapContainer = dynamic(
  () => import('react-leaflet').then((mod) => mod.MapContainer),
  { ssr: false }
);
const TileLayer = dynamic(() => import('react-leaflet').then((mod) => mod.TileLayer), { ssr: false });
const CircleMarker = dynamic(
  () => import('react-leaflet').then((mod) => mod.CircleMarker),
  { ssr: false }
);
const Popup = dynamic(() => import('react-leaflet').then((mod) => mod.Popup), { ssr: false });

interface MapViewProps {
  hotspots?: Hotspot[];
  restaurants?: Restaurant[];
  showHighRisk?: boolean;
}

export default function MapView({ hotspots = [], restaurants = [], showHighRisk = false }: MapViewProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="flex h-[500px] items-center justify-center rounded-xl bg-slate-100">
        <p className="text-slate-500">Loading map...</p>
      </div>
    );
  }

  const center: [number, number] = [40.4167, -86.8753];

  const markers = showHighRisk
    ? restaurants
        .filter((r) => r.latitude && r.longitude && r.risk_level === 'High Risk')
        .map((r) => ({
          lat: Number(r.latitude),
          lng: Number(r.longitude),
          label: r.name,
          detail: `Risk: ${r.risk_score ?? 'N/A'}`,
          color: '#ef4444',
          radius: 10,
        }))
    : hotspots
        .filter((h) => h.latitude && h.longitude)
        .map((h) => ({
          lat: h.latitude!,
          lng: h.longitude!,
          label: `${h.city} (${h.zip_code})`,
          detail: `${h.total_violations} violations`,
          color:
            h.violations_per_restaurant > 5
              ? '#ef4444'
              : h.violations_per_restaurant > 2
                ? '#f59e0b'
                : '#22c55e',
          radius: Math.min(8 + h.total_violations / 10, 25),
        }));

  return (
    <div className="h-[500px] overflow-hidden rounded-xl border border-slate-200">
      <MapContainer center={center} zoom={11} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {markers.map((m, i) => (
          <CircleMarker
            key={i}
            center={[m.lat, m.lng]}
            radius={m.radius}
            pathOptions={{ color: m.color, fillColor: m.color, fillOpacity: 0.6 }}
          >
            <Popup>
              <strong>{m.label}</strong>
              <br />
              {m.detail}
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}
