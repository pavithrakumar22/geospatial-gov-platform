'use client'

import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import { authService } from '@/lib/auth'
import { UserRole } from '@/types'
import {
  AlertCircle,
  BarChart3,
  ChevronRight,
  Globe,
  LayoutDashboard,
  LogOut,
  Map,
  Settings,
  Shield,
  Users
} from 'lucide-react'
import { useRouter } from 'next/navigation'
import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'

export default function DashboardPage() {
  const router = useRouter()
  const [userRole, setUserRole] = useState<UserRole | null>(null)
  const [loading, setLoading] = useState(true)
  const [testingToken, setTestingToken] = useState(false)

  useEffect(() => {
    if (!authService.isAuthenticated()) {
      router.push('/login')
      return
    }
    
    const role = authService.getUserRole()
    setUserRole(role)
    setLoading(false)
  }, [router])

  const handleLogout = () => {
    authService.logout()
    toast.success('Logged out successfully')
  }

  const handleTestToken = async () => {
    setTestingToken(true)
    try {
      const token = authService.getToken()
      if (!token) {
        toast.error('No token found')
        return
      }

      const response = await fetch('/api/auth/me', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error(`Token validation failed: ${response.statusText}`)
      }

      const data = await response.json()
      toast.success('✅ Token is valid and working!')
      console.log('Token validation response:', data)
    } catch (error: any) {
      console.error('Token test error:', error)
      toast.error(error.message || 'Token validation failed')
    } finally {
      setTestingToken(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-primary-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
          <p className="mt-4 text-slate-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  const getRoleBadge = (role: UserRole) => {
    const styles = {
      [UserRole.ADMIN]: 'bg-red-100 text-red-800 border-red-200',
      [UserRole.ANALYST]: 'bg-blue-100 text-blue-800 border-blue-200',
      [UserRole.VIEWER]: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    }
    
    return (
      <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border ${styles[role]}`}>
        <Shield className="w-3 h-3 mr-1.5" />
        {role}
      </span>
    )
  }

  const features = [
    {
      icon: <Map className="w-5 h-5" />,
      title: 'Map Visualization',
      description: 'Interactive geospatial maps with real-time data',
      color: 'text-blue-600 bg-blue-50',
    },
    {
      icon: <BarChart3 className="w-5 h-5" />,
      title: 'Analytics Dashboard',
      description: 'Comprehensive data analysis and reporting',
      color: 'text-emerald-600 bg-emerald-50',
    },
    {
      icon: <AlertCircle className="w-5 h-5" />,
      title: 'Alert System',
      description: 'Real-time anomaly detection and notifications',
      color: 'text-amber-600 bg-amber-50',
    },
    {
      icon: <Users className="w-5 h-5" />,
      title: 'User Management',
      description: 'Role-based access control and administration',
      color: 'text-purple-600 bg-purple-50',
    },
  ]

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur supports-[backdrop-filter]:bg-white/60">
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-primary-500 flex items-center justify-center">
                <Globe className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-lg font-semibold text-slate-900">
                  Geospatial Analytics Platform
                </h1>
                <p className="text-sm text-slate-600">
                  Government Decision Support System
                </p>
              </div>
            </div>

            <div className="flex items-center gap-4">
              {userRole && getRoleBadge(userRole)}
              <Button
                variant="ghost"
                size="sm"
                onClick={handleLogout}
                className="gap-2"
              >
                <LogOut className="w-4 h-4" />
                Sign Out
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="p-6 max-w-7xl mx-auto">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-slate-900 mb-2">
            Welcome to the Dashboard
          </h2>
          <p className="text-slate-600">
            {userRole === UserRole.ADMIN && 'You have full administrative access to manage the geospatial analytics platform.'}
            {userRole === UserRole.ANALYST && 'You have analyst privileges to view and analyze geospatial data.'}
            {userRole === UserRole.VIEWER && 'You have viewer access to monitor geospatial analytics and reports.'}
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-600">Active Sessions</p>
                  <p className="text-2xl font-bold text-slate-900">1</p>
                </div>
                <div className="w-10 h-10 rounded-lg bg-primary-50 flex items-center justify-center">
                  <Users className="w-5 h-5 text-primary-600" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-600">System Status</p>
                  <p className="text-2xl font-bold text-emerald-600">Operational</p>
                </div>
                <div className="w-10 h-10 rounded-lg bg-emerald-50 flex items-center justify-center">
                  <LayoutDashboard className="w-5 h-5 text-emerald-600" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-600">API Version</p>
                  <p className="text-2xl font-bold text-slate-900">1.0.0</p>
                </div>
                <div className="w-10 h-10 rounded-lg bg-blue-50 flex items-center justify-center">
                  <Settings className="w-5 h-5 text-blue-600" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Features Grid */}
        <div className="mb-8">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">
            Platform Features
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <Card key={index} className="hover:shadow-md transition-shadow">
                <CardContent className="p-5">
                  <div className={`w-12 h-12 rounded-xl ${feature.color} flex items-center justify-center mb-4`}>
                    {feature.icon}
                  </div>
                  <h4 className="font-semibold text-slate-900 mb-2">
                    {feature.title}
                  </h4>
                  <p className="text-sm text-slate-600">
                    {feature.description}
                  </p>
                  <div className="mt-4 flex items-center text-sm text-primary-600 font-medium">
                    <span>Learn more</span>
                    <ChevronRight className="w-4 h-4 ml-1" />
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* Quick Actions */}
        <div>
          <h3 className="text-lg font-semibold text-slate-900 mb-4">
            Quick Actions
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card>
              <CardContent className="p-5">
                <h4 className="font-semibold text-slate-900 mb-2">
                  Test Authentication
                </h4>
                <p className="text-sm text-slate-600 mb-4">
                  Verify your JWT token is working correctly
                </p>
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={handleTestToken}
                  loading={testingToken}
                >
                  {testingToken ? 'Testing...' : 'Test Token'}
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-5">
                <h4 className="font-semibold text-slate-900 mb-2">
                  View API Documentation
                </h4>
                <p className="text-sm text-slate-600 mb-4">
                  Explore available endpoints and test API calls
                </p>
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={() => window.open('http://localhost:8000/docs', '_blank')}
                >
                  Open Swagger UI
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-5 flex flex-col h-full">
                <h4 className="font-semibold text-slate-900 mb-2">
                  Manage Regions
                </h4>
                <p className="text-sm text-slate-600 mb-4">
                  View existing regions, draw new polygons, and manage geospatial areas.
                </p>
                <div className="mt-auto flex justify-between items-center">
                  <span className="inline-flex items-center text-sm text-primary-600 font-medium gap-2">
                    <Map className="w-4 h-4" />
                    Regions workspace
                  </span>
                  <Button 
                    variant="primary" 
                    size="sm"
                    onClick={() => router.push('/regions')}
                    className="gap-2"
                  >
                    Open
                    <ChevronRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 mt-12">
        <div className="px-6 py-4">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <p className="text-sm text-slate-600">
              © 2024 Government Geospatial Platform. All rights reserved.
            </p>
            <div className="flex items-center gap-4 mt-2 md:mt-0">
              <span className="text-sm text-slate-600">Environment:</span>
              <span className="px-2 py-1 text-xs font-medium bg-slate-100 text-slate-700 rounded">
                Development
              </span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}