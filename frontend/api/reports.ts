import { axiosInstance } from './axios'

export interface CreditUnionSummary {
  total_members: number
  active_members: number
  total_balance: number
  total_loans: number
  active_loans: number
  total_loan_amount: number
  total_interest_distributed: number
}

export interface MemberBalance {
  member_id: number
  full_name: string
  is_active: boolean
  current_balance: number
  updated_at: string
}

export interface LoanPerformance {
  loan_id: number
  borrower_type: string
  borrower_id?: number
  guarantor_id?: number
  principal: number
  interest_rate: number
  status: string
  start_date: string
  end_date?: string
  total_principal_paid: number
  total_interest_paid: number
  remaining_principal: number
  guarantor_count: number
}

export interface MonthlyDistribution {
  year: number
  month?: number
  member_totals: Record<number, {
    base_distributions: number
    guarantor_bonuses: number
    total_distributions: number
    distribution_count: number
  }>
  total_distributions: number
}

export interface CashFlowTransaction {
  trans_id: number
  transaction_type: string
  debit_account?: string
  credit_account?: string
  amount: number
  reference_id?: number
  notes?: string
  transaction_date: string
  running_balance: number
}

export interface CashFlowReport {
  transactions: CashFlowTransaction[]
  final_balance: number
  transaction_count: number
}

export interface MemberDetailedReport {
  member: {
    member_id: number
    full_name: string
    is_active: boolean
    joined_date: string
  }
  balance: {
    current_balance: number
    updated_at?: string
  }
  funds: {
    total_deposits: number
    total_withdrawals: number
    count: number
  }
  loans: {
    as_guarantor: number
    as_borrower: number
  }
  distributions: {
    total_amount: number
    count: number
  }
}

export interface SystemHealth {
  status: 'healthy' | 'unhealthy'
  database_connection: 'connected' | 'failed'
  counts: {
    members: number
    loans: number
    payments: number
    distributions: number
  }
  recent_activity: {
    payments_last_30_days: number
    distributions_last_30_days: number
  }
  timestamp: string
  error?: string
}

export const reportsAPI = {
  getCreditUnionSummary: async (): Promise<CreditUnionSummary> => {
    const response = await axiosInstance.get('/api/v1/reports/credit-union/summary')
    return response.data
  },

  getMemberBalances: async (params?: {
    active_only?: boolean
    min_balance?: number
    max_balance?: number
  }): Promise<MemberBalance[]> => {
    const response = await axiosInstance.get('/api/v1/reports/members/balances', { params })
    return response.data
  },

  getLoansPerformance: async (params?: {
    status?: string
    borrower_type?: string
    start_date?: string
    end_date?: string
  }): Promise<LoanPerformance[]> => {
    const response = await axiosInstance.get('/api/v1/reports/loans/performance', { params })
    return response.data
  },

  getMonthlyDistributions: async (params: {
    year: number
    month?: number
    member_id?: number
  }): Promise<MonthlyDistribution> => {
    const response = await axiosInstance.get('/api/v1/reports/distributions/monthly', { params })
    return response.data
  },

  getCashFlow: async (params?: {
    start_date?: string
    end_date?: string
    transaction_type?: string
  }): Promise<CashFlowReport> => {
    const response = await axiosInstance.get('/api/v1/reports/cash-flow', { params })
    return response.data
  },

  getMemberDetailedReport: async (memberId: number, params?: {
    start_date?: string
    end_date?: string
  }): Promise<MemberDetailedReport> => {
    const response = await axiosInstance.get(`/api/v1/reports/member/${memberId}/detailed`, { params })
    return response.data
  },

  getSystemHealth: async (): Promise<SystemHealth> => {
    const response = await axiosInstance.get('/api/v1/reports/system/health')
    return response.data
  }
}
