import { UserRole } from '@/types'

// Use relative path for API calls (will be proxied by Next.js)
const API_BASE = '/api'

export interface AuthResponse {
  access_token: string
  token_type: string
  user_id: string
  role: UserRole
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  name: string
  email: string
  password: string
  role: UserRole
}

class AuthService {
  private tokenKey = 'geo_auth_token'
  private userKey = 'geo_user_data'

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const formData = new URLSearchParams()
    formData.append('username', credentials.email)
    formData.append('password', credentials.password)
    formData.append('grant_type', 'password')

    const loginUrl = `${API_BASE}/auth/login`
    console.log('🔐 Attempting login to:', loginUrl)
    console.log('📧 Email:', credentials.email)

    try {
      const response = await fetch(loginUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData,
      })

      console.log('📡 Response status:', response.status)

      if (!response.ok) {
        let errorMessage = 'Login failed'
        try {
          const errorData = await response.json()
          errorMessage = errorData.detail || errorMessage
        } catch {
          const text = await response.text()
          errorMessage = text || errorMessage
        }
        console.error('❌ Login error:', errorMessage)
        throw new Error(errorMessage)
      }

      const data: AuthResponse = await response.json()
      console.log('✅ Login successful, token received')
      this.setToken(data.access_token)
      this.setUserData(data)
      return data
    } catch (error: any) {
      console.error('🔥 Error details:', error.message)
      if (error instanceof TypeError && error.message === 'Failed to fetch') {
        console.error('❌ Network error - Cannot reach backend')
        throw new Error('Unable to connect to server. Please ensure backend is running on port 8000.')
      }
      throw error
    }
  }

  async register(data: RegisterData): Promise<any> {
    try {
      const response = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      })

      if (!response.ok) {
        let errorMessage = 'Registration failed'
        try {
          const errorData = await response.json()
          errorMessage = errorData.detail || errorMessage
        } catch {
          const text = await response.text()
          errorMessage = text || errorMessage
        }
        throw new Error(errorMessage)
      }

      return response.json()
    } catch (error: any) {
      if (error instanceof TypeError && error.message === 'Failed to fetch') {
        throw new Error('Unable to connect to server. Please ensure backend is running on port 8000.')
      }
      throw error
    }
  }

  logout(): void {
    localStorage.removeItem(this.tokenKey)
    localStorage.removeItem(this.userKey)
    window.location.href = '/login'
  }

  getToken(): string | null {
    if (typeof window === 'undefined') return null
    try {
      return localStorage.getItem(this.tokenKey)
    } catch {
      return null
    }
  }

  isAuthenticated(): boolean {
    return !!this.getToken()
  }

  getUserRole(): UserRole | null {
    const userData = this.getUserData()
    return userData?.role || null
  }

  getAuthHeaders(): HeadersInit {
    const token = this.getToken()
    return token ? { Authorization: `Bearer ${token}` } : {}
  }

  private setToken(token: string): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem(this.tokenKey, token)
    }
  }

  private setUserData(data: AuthResponse): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem(this.userKey, JSON.stringify({
        user_id: data.user_id,
        role: data.role
      }))
    }
  }

  private getUserData(): { user_id: string; role: UserRole } | null {
    if (typeof window === 'undefined') return null
    try {
      const data = localStorage.getItem(this.userKey)
      return data ? JSON.parse(data) : null
    } catch {
      return null
    }
  }
}

export const authService = new AuthService()