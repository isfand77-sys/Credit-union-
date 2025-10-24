import { axiosInstance } from './axios'

export interface OrganizationCreate {
  name: string
  description?: string
  address?: string
  phone?: string
  email?: string
  website?: string
  admin_email: string
  admin_password: string
  admin_full_name: string
}

export interface OrganizationUpdate {
  name?: string
  description?: string
  address?: string
  phone?: string
  email?: string
  website?: string
  status?: 'active' | 'inactive' | 'suspended'
}

export const organizationsAPI = {
  getOrganizations: async (params?: { skip?: number; limit?: number }) => {
    const response = await axiosInstance.get('/api/v1/organizations', { params })
    return response.data
  },

  getOrganization: async (orgId: number) => {
    const response = await axiosInstance.get(`/api/v1/organizations/${orgId}`)
    return response.data
  },

  createOrganization: async (data: OrganizationCreate) => {
    const response = await axiosInstance.post('/api/v1/organizations/register', data)
    return response.data
  },

  updateOrganization: async (orgId: number, data: OrganizationUpdate) => {
    const response = await axiosInstance.put(`/api/v1/organizations/${orgId}`, data)
    return response.data
  },

  deleteOrganization: async (orgId: number) => {
    const response = await axiosInstance.delete(`/api/v1/organizations/${orgId}`)
    return response.data
  },

  getOrganizationStats: async (orgId: number) => {
    const response = await axiosInstance.get(`/api/v1/organizations/${orgId}/stats`)
    return response.data
  }
}

