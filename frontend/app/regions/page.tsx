'use client'

import { authService } from '@/lib/auth'
import dynamic from 'next/dynamic'
import { useRouter } from 'next/navigation'
import { useEffect, useState } from 'react'

const MapView = dynamic(() => import('@/components/map/RegionMap'), {
  ssr: false,
  loading: () => <div className="h-screen flex items-center justify-center">Loading map...</div>
})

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

export default function RegionsPage() {
  const router = useRouter()
  const [regions, setRegions] = useState<Region[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [userRole, setUserRole] = useState<string | null>(null)
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  useEffect(() => {
    if (!mounted) return

    const isAuth = authService.isAuthenticated()
    if (!isAuth) {
      console.log('Not authenticated, redirecting to login')
      router.push('/login')
      return
    }

    const role = authService.getUserRole()
    console.log('User role:', role)
    setUserRole(role)

    fetchRegions()
  }, [mounted, router])

  const fetchRegions = async () => {
    try {
      const token = authService.getToken()
      if (!token) {
        console.log('No token found, redirecting to login')
        router.push('/login')
        return
      }

      console.log('Fetching regions with token:', token.substring(0, 20) + '...')

      const response = await fetch('/api/regions/', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        redirect: 'follow',
      })

      console.log('Response status:', response.status)

      if (response.status === 401) {
        console.log('Token expired (401), logging out')
        authService.logout()
        return
      }

      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`Failed to fetch regions: ${response.status} ${errorText}`)
      }

      const data = await response.json()
      console.log('Regions loaded:', data)
      setRegions(data)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load regions'
      console.error('Error:', message)
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const handleRegionCreated = () => {
    fetchRegions()
  }

  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center">
        <div className="text-lg">Loading regions...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="h-screen flex items-center justify-center">
        <div className="text-red-500">{error}</div>
      </div>
    )
  }

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-white border-b px-6 py-4">
        <h1 className="text-2xl font-bold">Regions</h1>
        {userRole === 'ADMIN' && <p className="text-sm text-gray-500">You can draw new regions on the map</p>}
      </header>
      <div className="flex-1">
        <MapView regions={regions} userRole={userRole} onRegionCreated={handleRegionCreated} />
      </div>
    </div>
  )
}
