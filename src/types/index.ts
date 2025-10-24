export interface User {
  user_id: number
  username: string
  email: string
  full_name: string
  role: 'super_admin' | 'org_admin' | 'org_member' | 'org_borrower'
  status: 'active' | 'inactive' | 'pending'
  org_id: number
  last_login?: string
  created_at: string
  updated_at: string
}

export interface Organization {
  org_id: number
  name: string
  description?: string
  address?: string
  phone?: string
  email?: string
  website?: string
  status: 'active' | 'inactive' | 'suspended'
  created_at: string
  updated_at: string
}

export interface Member {
  member_id: number
  user_id?: number
  org_id: number
  full_name: string
  email?: string
  phone?: string
  address?: string
  member_number: string
  joined_date: string
  is_active: boolean
  member_type: 'internal' | 'external'
  created_at: string
  updated_at: string
}

export interface AuthContextType {
  user: User | null
  login: (email: string, password: string) => Promise<void>
  register: (fullName: string, email: string, password: string, orgId?: number) => Promise<void>
  logout: () => void
  isAuthenticated: boolean
  loading: boolean
}

export interface ApiResponse<T> {
  data: T
  message?: string
  status: number
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  limit: number
}

export interface ChartData {
  name: string
  value: number
  color?: string
}

export interface TimeSeriesData {
  date: string
  value: number
  label?: string
}
