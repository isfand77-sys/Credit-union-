import { axiosInstance } from './axios'

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  full_name: string
  email: string
  password: string
  org_id: number
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: {
    user_id: number
    username: string
    email: string
    full_name: string
    role: string
    status: string
    org_id: number
    last_login?: string
    created_at: string
    updated_at: string
  }
  organization: {
    org_id: number
    name: string
    description?: string
    address?: string
    phone?: string
    email?: string
    website?: string
    status: string
    created_at: string
    updated_at: string
  }
}

export const authAPI = {
  login: async (data: LoginRequest): Promise<AuthResponse> => {
    const response = await axiosInstance.post('/auth/login', data)
    return response.data
  },

  register: async (data: RegisterRequest): Promise<AuthResponse> => {
    const response = await axiosInstance.post('/auth/register', data)
    return response.data
  },

  logout: () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    localStorage.removeItem('organization')
  },

  getCurrentUser: () => {
    const user = localStorage.getItem('user')
    return user ? JSON.parse(user) : null
  },

  getCurrentOrganization: () => {
    const organization = localStorage.getItem('organization')
    return organization ? JSON.parse(organization) : null
  },

  getToken: () => {
    return localStorage.getItem('token')
  },

  isAuthenticated: () => {
    return !!localStorage.getItem('token')
  }
}
