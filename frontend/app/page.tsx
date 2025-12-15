import { MapView } from '@/components/map/map-view'

export default function Home() {
  return (
    <main className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">
          Government Geospatial Analytics Platform
        </h1>
        <p className="text-gray-600 mb-6">
          Secure geospatial analytics for government decision-making
        </p>
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-lg p-4 h-[600px]">
              <MapView />
            </div>
          </div>
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-lg p-4">
              <h2 className="font-semibold mb-3">System Status</h2>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span>API Service</span>
                  <span className="text-green-600">✓ Operational</span>
                </div>
                <div className="flex justify-between">
                  <span>Database</span>
                  <span className="text-green-600">✓ Connected</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}