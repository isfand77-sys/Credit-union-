import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { authAPI } from '../api/auth'
import { User, Organization, AuthContextType } from '../types'
import toast from 'react-hot-toast'

interface AuthContextMultitenantType extends Omit<AuthContextType, 'register'> {
  organization: Organization | null
  register: (fullName: string, email: string, password: string, orgId: number) => Promise<void>
}

const AuthContext = createContext<AuthContextMultitenantType | undefined>(undefined)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

interface AuthProviderProps {
  children: ReactNode
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [organization, setOrganization] = useState<Organization | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const initAuth = () => {
      const token = authAPI.getToken()
      const userData = authAPI.getCurrentUser()
      const orgData = authAPI.getCurrentOrganization()
      
      if (token && userData) {
        setUser(userData)
        if (orgData) {
          setOrganization(orgData)
        }
      }
      setLoading(false)
    }

    initAuth()
  }, [])

  const login = async (email: string, password: string) => {
    try {
      setLoading(true)
      const response = await authAPI.login({ email, password })
      
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))
      localStorage.setItem('organization', JSON.stringify(response.organization))
      
      setUser(response.user as User)
      setOrganization(response.organization as Organization)
      toast.success('Login successful!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Login failed')
      throw error
    } finally {
      setLoading(false)
    }
  }

  const register = async (fullName: string, email: string, password: string, orgId: number = 1) => {
    try {
      setLoading(true)
      const response = await authAPI.register({ 
        full_name: fullName, 
        email, 
        password,
        org_id: orgId
      })
      
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))
      localStorage.setItem('organization', JSON.stringify(response.organization))
      
      setUser(response.user as User)
      setOrganization(response.organization as Organization)
      toast.success('Registration successful!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Registration failed')
      throw error
    } finally {
      setLoading(false)
    }
  }

  const logout = () => {
    authAPI.logout()
    setUser(null)
    setOrganization(null)
    toast.success('Logged out successfully')
  }

  const value: AuthContextMultitenantType = {
    user,
    organization,
    login,
    register,
    logout,
    isAuthenticated: !!user,
    loading
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
