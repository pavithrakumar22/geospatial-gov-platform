'use client'

import { Button } from '@/components/ui/Button'
import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { authService } from '@/lib/auth'
import { UserRole } from '@/types'
import {
    Building2,
    Eye,
    EyeOff,
    Lock,
    Mail,
    Shield,
    User
} from 'lucide-react'
import { useRouter } from 'next/navigation'
import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'

export default function LoginPage() {
  const router = useRouter()
  const [isLogin, setIsLogin] = useState(true)
  const [loading, setLoading] = useState(false)
  const [isChecking, setIsChecking] = useState(true)
  const [showPassword, setShowPassword] = useState(false)
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: UserRole.VIEWER,
  })

  useEffect(() => {
    // Check if user is already logged in
    if (authService.isAuthenticated()) {
      router.push('/dashboard')
    } else {
      setIsChecking(false)
    }
  }, [router])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      if (isLogin) {
        // Login
        await authService.login({
          email: formData.email,
          password: formData.password,
        })
        toast.success('Login successful')
        router.push('/dashboard')
      } else {
        // Register
        if (formData.password !== formData.confirmPassword) {
          throw new Error('Passwords do not match')
        }
        await authService.register({
          name: formData.name,
          email: formData.email,
          password: formData.password,
          role: formData.role,
        })
        toast.success('Registration successful')
        // Auto-login after registration
        await authService.login({
          email: formData.email,
          password: formData.password,
        })
        router.push('/dashboard')
      }
    } catch (err: any) {
      toast.error(err.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const resetForm = () => {
    setFormData({
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
      role: UserRole.VIEWER,
    })
    setIsLogin(!isLogin)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-white flex items-center justify-center p-4">
      {isChecking ? (
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-primary-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
          <p className="mt-4 text-slate-600">Checking authentication...</p>
        </div>
      ) : (
        <div className="w-full max-w-md">
          {/* Logo/Header */}
          <div className="text-center mb-8 animate-fade-in">
            <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-primary-500 text-white mb-4">
              <Building2 size={24} />
            </div>
            <h1 className="text-2xl font-bold text-slate-900">
              Government Geospatial Platform
            </h1>
            <p className="text-slate-600 mt-2">
              Secure analytics for government decision-making
            </p>
          </div>

          {/* Auth Card */}
          <Card className="animate-slide-up">
            <CardHeader>
              <div className="text-center">
                <h2 className="text-xl font-semibold text-slate-900">
                  {isLogin ? 'Sign in to your account' : 'Create new account'}
                </h2>
                <p className="text-slate-600 mt-1 text-sm">
                  {isLogin 
                    ? 'Enter your credentials to access the dashboard'
                    : 'Register for government platform access'
                  }
                </p>
              </div>
            </CardHeader>

            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-5">
                {!isLogin && (
                  <div className="space-y-4">
                    <div>
                      <Input
                        label="Full Name"
                        name="name"
                        type="text"
                        required
                        value={formData.name}
                        onChange={handleChange}
                        placeholder="John Doe"
                        leftIcon={<User className="h-4 w-4 text-slate-400" />}
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-slate-700 mb-1.5">
                        Role
                      </label>
                      <select
                        name="role"
                        value={formData.role}
                        onChange={handleChange}
                        className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-slate-900 
                          focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20
                          transition-all duration-200"
                      >
                        <option value={UserRole.VIEWER}>Viewer</option>
                        <option value={UserRole.ANALYST}>Analyst</option>
                        <option value={UserRole.ADMIN}>Administrator</option>
                      </select>
                    </div>
                  </div>
                )}

                <Input
                  label="Email Address"
                  name="email"
                  type="email"
                  required
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="user@gov.in"
                  leftIcon={<Mail className="h-4 w-4 text-slate-400" />}
                />

                <div>
                  <Input
                    label="Password"
                    name="password"
                    type={showPassword ? 'text' : 'password'}
                    required
                    value={formData.password}
                    onChange={handleChange}
                    placeholder="••••••••"
                    minLength={8}
                    leftIcon={<Lock className="h-4 w-4 text-slate-400" />}
                    rightIcon={
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? (
                          <EyeOff className="h-4 w-4" />
                        ) : (
                          <Eye className="h-4 w-4" />
                        )}
                      </button>
                    }
                  />
                  <p className="mt-1.5 text-xs text-slate-500">
                    Must be at least 8 characters with uppercase and number
                  </p>
                </div>

                {!isLogin && (
                  <Input
                    label="Confirm Password"
                    name="confirmPassword"
                    type="password"
                    required
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    placeholder="••••••••"
                    leftIcon={<Shield className="h-4 w-4 text-slate-400" />}
                  />
                )}

                <Button
                  type="submit"
                  loading={loading}
                  className="w-full"
                  size="lg"
                >
                  {isLogin ? 'Sign In' : 'Create Account'}
                </Button>
              </form>
            </CardContent>

            <CardFooter>
              <div className="w-full text-center">
                <button
                  type="button"
                  onClick={resetForm}
                  className="text-sm text-primary-600 hover:text-primary-700 font-medium"
                >
                  {isLogin 
                    ? 'Need an account? Register here'
                    : 'Already have an account? Sign in'
                  }
                </button>
              </div>
            </CardFooter>
          </Card>

          {/* Demo Credentials */}
          <div className="mt-6 text-center animate-fade-in">
            <p className="text-sm text-slate-600 mb-2">
              Demo credentials for testing:
            </p>
            <div className="inline-flex flex-col items-start bg-slate-50 rounded-lg p-3 text-sm">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                <span className="font-medium">Admin:</span>
                <span className="text-slate-600">admin@gov.in</span>
              </div>
              <div className="text-slate-500 ml-4">Password: Admin@123</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}