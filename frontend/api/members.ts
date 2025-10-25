import { axiosInstance } from './axios'

export interface Member {
  member_id: number
  full_name: string
  joined_date: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface MemberCreate {
  full_name: string
  is_active?: boolean
}

export interface MemberUpdate {
  full_name?: string
  is_active?: boolean
}

export interface MemberWithBalance extends Member {
  member_balance?: {
    member_id: number
    current_balance: number
    updated_at: string
  }
  total_distributions?: number
}

export interface Fund {
  fund_id: number
  member_id: number
  amount: number
  deposit_date: string
  withdrawal_date?: string
  notes?: string
  created_at: string
}

export interface FundCreate {
  amount: number
  notes?: string
  deposit_date?: string
  withdrawal_date?: string
}

export interface MemberSummary {
  member: Member
  current_balance: number
  total_deposits: number
  total_withdrawals: number
  total_distributions: number
  loans_as_guarantor: number
  active_guarantees: number
}

export const membersAPI = {
  getMembers: async (params?: {
    skip?: number
    limit?: number
    active_only?: boolean
  }) => {
    const response = await axiosInstance.get('/api/v1/members', { params })
    return response.data
  },

  getMember: async (id: number): Promise<MemberWithBalance> => {
    const response = await axiosInstance.get(`/api/v1/members/${id}`)
    return response.data
  },

  createMember: async (data: MemberCreate): Promise<Member> => {
    const response = await axiosInstance.post('/api/v1/members', data)
    return response.data
  },

  updateMember: async (id: number, data: MemberUpdate): Promise<Member> => {
    const response = await axiosInstance.put(`/api/v1/members/${id}`, data)
    return response.data
  },

  deleteMember: async (id: number) => {
    const response = await axiosInstance.delete(`/api/v1/members/${id}`)
    return response.data
  },

  getMemberSummary: async (id: number): Promise<MemberSummary> => {
    const response = await axiosInstance.get(`/api/v1/members/${id}/summary`)
    return response.data
  },

  addFund: async (memberId: number, data: FundCreate): Promise<Fund> => {
    const response = await axiosInstance.post(`/api/v1/members/${memberId}/funds`, data)
    return response.data
  },

  getMemberFunds: async (memberId: number, params?: {
    skip?: number
    limit?: number
  }) => {
    const response = await axiosInstance.get(`/api/v1/members/${memberId}/funds`, { params })
    return response.data
  },

  getMemberBalance: async (memberId: number) => {
    const response = await axiosInstance.get(`/api/v1/members/${memberId}/balance`)
    return response.data
  }
}
