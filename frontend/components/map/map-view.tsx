
"use client"

import { Icon, type LatLngExpression } from "leaflet"
import "leaflet/dist/leaflet.css"
import { useMemo } from "react"
import { MapContainer, Marker, Popup, TileLayer } from "react-leaflet"

type SiteMarker = {
	name: string
	status: "operational" | "degraded" | "offline"
	position: LatLngExpression
}

const defaultIcon = new Icon({
	iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
	iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
	shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
	iconSize: [25, 41],
	iconAnchor: [12, 41],
	popupAnchor: [1, -34],
	shadowSize: [41, 41],
})

const statusLabel: Record<SiteMarker["status"], string> = {
	operational: "Operational",
	degraded: "Degraded",
	offline: "Offline",
}

export function MapView() {
	const markers = useMemo<SiteMarker[]>(
		() => [
			{
				name: "Operations Center",
				status: "operational",
				position: [38.8977, -77.0365],
			},
			{
				name: "Field Sensor Cluster",
				status: "degraded",
				position: [38.8895, -77.0353],
			},
			{
				name: "Backup Hub",
				status: "offline",
				position: [38.9101, -77.0487],
			},
		],
		[],
	)

	const center: LatLngExpression = [38.9072, -77.0369]

	return (
		<div className="h-full w-full">
			<MapContainer
				center={center}
				zoom={12}
				scrollWheelZoom
				className="h-full w-full rounded-md"
			>
				<TileLayer
					attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
					url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
				/>

				{markers.map((site) => (
					<Marker key={site.name} position={site.position} icon={defaultIcon}>
						<Popup>
							<div className="space-y-1">
								<p className="font-semibold">{site.name}</p>
								<p className="text-sm text-gray-600">{statusLabel[site.status]}</p>
							</div>
						</Popup>
					</Marker>
				))}
			</MapContainer>
		</div>
	)
}
