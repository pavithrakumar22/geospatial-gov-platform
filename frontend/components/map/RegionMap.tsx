'use client'

import { authService } from '@/lib/auth'
import L from 'leaflet'
import 'leaflet-draw'
import 'leaflet-draw/dist/leaflet.draw.css'
import 'leaflet/dist/leaflet.css'
import { useEffect, useRef, useState } from 'react'

interface Region {
  id: string
  name: string
  description: string | null
  geometry: {
    type: string
    coordinates: number[][][]
  }
  created_at: string
}

interface RegionMapProps {
  regions: Region[]
  userRole: string | null
  onRegionCreated?: () => void
}

interface DrawnGeometry {
  type: 'Polygon'
  coordinates: number[][][]
}

export default function RegionMap({ regions, userRole, onRegionCreated }: RegionMapProps) {
  const mapRef = useRef<L.Map | null>(null)
  const mapContainerRef = useRef<HTMLDivElement>(null)
  const layersRef = useRef<Map<string, L.GeoJSON>>(new Map())
  const drawnItemsRef = useRef<L.FeatureGroup | null>(null)
  const [selectedRegion, setSelectedRegion] = useState<string | null>(null)
  const [showDialog, setShowDialog] = useState(false)
  const [formData, setFormData] = useState({ name: '', description: '' })
  const [drawnGeometry, setDrawnGeometry] = useState<DrawnGeometry | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [isDrawing, setIsDrawing] = useState(false)
  const drawPointsRef = useRef<L.LatLng[]>([])
  const tempPolygonRef = useRef<L.Polyline | null>(null)

  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return

    const map = L.map(mapContainerRef.current).setView([20.5937, 78.9629], 5)

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    }).addTo(map)

    const drawnItems = new L.FeatureGroup()
    map.addLayer(drawnItems)
    drawnItemsRef.current = drawnItems

    if (userRole === 'ADMIN') {
      let isDrawingMode = false
      
      const drawButton = document.createElement('button')
      drawButton.innerHTML = '🖍️ Draw Polygon'
      drawButton.style.cssText = 'padding: 8px 12px; background: white; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; font-size: 12px;'
      drawButton.onclick = () => {
        isDrawingMode = !isDrawingMode
        setIsDrawing(isDrawingMode)
        drawButton.style.background = isDrawingMode ? '#e3f2fd' : 'white'
      }
      
      const controlDiv = document.createElement('div')
      controlDiv.style.cssText = 'background: white; padding: 8px; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'
      controlDiv.appendChild(drawButton)
      
      map.on('click', (e: L.LeafletMouseEvent) => {
        if (!isDrawingMode) return
        
        drawPointsRef.current.push(e.latlng)
        
        if (tempPolygonRef.current) {
          map.removeLayer(tempPolygonRef.current)
        }
        
        if (drawPointsRef.current.length > 1) {
          tempPolygonRef.current = L.polyline(drawPointsRef.current, { color: '#3b82f6', weight: 2 }).addTo(map)
        }
      })
      
      map.on('contextmenu', (e: L.LeafletMouseEvent) => {
        L.DomEvent.preventDefault(e)
        if (!isDrawingMode || drawPointsRef.current.length < 3) return
        
        const coordinates = drawPointsRef.current.map(p => [p.lng, p.lat])
        coordinates.push(coordinates[0])
        
        const geometry: DrawnGeometry = {
          type: 'Polygon',
          coordinates: [coordinates]
        }
        
        setDrawnGeometry(geometry)
        setShowDialog(true)
        setFormData({ name: '', description: '' })
        setIsDrawing(false)
        isDrawingMode = false
        drawButton.style.background = 'white'
        drawPointsRef.current = []
        if (tempPolygonRef.current) {
          map.removeLayer(tempPolygonRef.current)
          tempPolygonRef.current = null
        }
      })
    }

    mapRef.current = map

    return () => {
      if (mapRef.current) {
        mapRef.current.remove()
        mapRef.current = null
      }
    }
  }, [userRole])

  useEffect(() => {
    if (!mapRef.current || regions.length === 0) return

    layersRef.current.forEach(layer => {
      if (mapRef.current) {
        mapRef.current.removeLayer(layer)
      }
    })
    layersRef.current.clear()

    const bounds = L.latLngBounds([])

    regions.forEach(region => {
      const geoJsonLayer = L.geoJSON(region.geometry as any, {
        style: {
          color: selectedRegion === region.id ? '#ef4444' : '#3b82f6',
          weight: selectedRegion === region.id ? 3 : 2,
          opacity: 1,
          fillOpacity: 0.3,
          fillColor: selectedRegion === region.id ? '#ef4444' : '#3b82f6',
        },
        onEachFeature: (feature, layer) => {
          layer.bindPopup(`
            <div>
              <h3 style="font-weight: bold">${region.name}</h3>
              ${region.description ? `<p>${region.description}</p>` : ''}
            </div>
          `)

          layer.on('click', () => {
            setSelectedRegion(region.id)
            if ('getBounds' in layer) {
              const layerBounds = (layer as any).getBounds()
              if (mapRef.current) {
                mapRef.current.fitBounds(layerBounds, { padding: [50, 50] })
              }
            }
          })
        }
      })

      if (mapRef.current) {
        geoJsonLayer.addTo(mapRef.current)
        layersRef.current.set(region.id, geoJsonLayer)

        const layerBounds = geoJsonLayer.getBounds()
        if (layerBounds.isValid()) {
          bounds.extend(layerBounds)
        }
      }
    })

    if (bounds.isValid() && mapRef.current) {
      mapRef.current.fitBounds(bounds, { padding: [50, 50] })
    }
  }, [regions, selectedRegion])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!drawnGeometry || !formData.name.trim()) return

    setSubmitting(true)
    try {
      const token = authService.getToken()
      if (!token) {
        alert('Authentication failed')
        return
      }

      const response = await fetch('/api/regions/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: formData.name,
          description: formData.description || null,
          geometry: drawnGeometry,
        }),
        redirect: 'follow',
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Failed to create region')
      }

      if (drawnItemsRef.current) {
        drawnItemsRef.current.clearLayers()
      }
      setShowDialog(false)
      setDrawnGeometry(null)
      setFormData({ name: '', description: '' })
      onRegionCreated?.()
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to create region')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <>
      <div ref={mapContainerRef} className="w-full h-full" />
      
      {showDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-1000">
          <div className="bg-white rounded-lg shadow-lg p-6 w-96">
            <h2 className="text-xl font-bold mb-4">Create New Region</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Region Name *</label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter region name"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Description</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Optional description"
                  rows={3}
                />
              </div>
              <div className="flex gap-2 justify-end pt-4">
                <button
                  type="button"
                  onClick={() => {
                    setShowDialog(false)
                    setDrawnGeometry(null)
                    if (drawnItemsRef.current) {
                      drawnItemsRef.current.clearLayers()
                    }
                  }}
                  className="px-4 py-2 text-gray-700 border rounded-lg hover:bg-gray-100"
                  disabled={submitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400"
                  disabled={submitting}
                >
                  {submitting ? 'Creating...' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  )
}
