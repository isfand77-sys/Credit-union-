import { axiosInstance } from './axios'

export interface Loan {
  loan_id: number
  borrower_type: 'member' | 'external'
  borrower_id?: number
  guarantor_id?: number
  principal: number
  interest_rate: number
  start_date: string
  end_date?: string
  status: 'active' | 'paid' | 'defaulted' | 'cancelled'
  created_at: string
  updated_at: string
}

export interface LoanCreate {
  borrower_type: 'member' | 'external'
  borrower_id?: number
  guarantor_id?: number
  principal: number
  interest_rate: number
  start_date: string
  end_date?: string
}

export interface LoanUpdate {
  borrower_type?: 'member' | 'external'
  borrower_id?: number
  guarantor_id?: number
  principal?: number
  interest_rate?: number
  start_date?: string
  end_date?: string
  status?: 'active' | 'paid' | 'defaulted' | 'cancelled'
}

export interface LoanPayment {
  payment_id: number
  loan_id: number
  payment_date: string
  principal_paid: number
  interest_paid: number
  created_at: string
}

export interface LoanPaymentCreate {
  payment_date: string
  principal_paid: number
  interest_paid: number
}

export interface LoanPaymentUpdate {
  payment_date?: string
  principal_paid?: number
  interest_paid?: number
}

export interface Guarantee {
  guarantee_id: number
  loan_id: number
  guarantor_id: number
  risk_bonus_percent: number
  created_at: string
}

export interface GuaranteeCreate {
  guarantor_id: number
  risk_bonus_percent?: number
}

export interface GuaranteeUpdate {
  risk_bonus_percent?: number
}

export interface LoanWithDetails extends Loan {
  payments: LoanPayment[]
  guarantees: Guarantee[]
  total_principal_paid: number
  total_interest_paid: number
}

export const loansAPI = {
  getLoans: async (params?: {
    skip?: number
    limit?: number
    status?: string
    borrower_type?: string
  }) => {
    const response = await axiosInstance.get('/api/v1/loans', { params })
    return response.data
  },

  getLoan: async (id: number): Promise<LoanWithDetails> => {
    const response = await axiosInstance.get(`/api/v1/loans/${id}`)
    return response.data
  },

  createLoan: async (data: LoanCreate): Promise<Loan> => {
    const response = await axiosInstance.post('/api/v1/loans', data)
    return response.data
  },

  updateLoan: async (id: number, data: LoanUpdate): Promise<Loan> => {
    const response = await axiosInstance.put(`/api/v1/loans/${id}`, data)
    return response.data
  },

  deleteLoan: async (id: number) => {
    const response = await axiosInstance.delete(`/api/v1/loans/${id}`)
    return response.data
  },

  // Payments
  addPayment: async (loanId: number, data: LoanPaymentCreate): Promise<LoanPayment> => {
    const response = await axiosInstance.post(`/api/v1/loans/${loanId}/payments`, data)
    return response.data
  },

  getLoanPayments: async (loanId: number, params?: {
    skip?: number
    limit?: number
  }) => {
    const response = await axiosInstance.get(`/api/v1/loans/${loanId}/payments`, { params })
    return response.data
  },

  updatePayment: async (loanId: number, paymentId: number, data: LoanPaymentUpdate): Promise<LoanPayment> => {
    const response = await axiosInstance.put(`/api/v1/loans/${loanId}/payments/${paymentId}`, data)
    return response.data
  },

  // Guarantees
  addGuarantee: async (loanId: number, data: GuaranteeCreate): Promise<Guarantee> => {
    const response = await axiosInstance.post(`/api/v1/loans/${loanId}/guarantees`, data)
    return response.data
  },

  getLoanGuarantees: async (loanId: number) => {
    const response = await axiosInstance.get(`/api/v1/loans/${loanId}/guarantees`)
    return response.data
  },

  updateGuarantee: async (loanId: number, guaranteeId: number, data: GuaranteeUpdate): Promise<Guarantee> => {
    const response = await axiosInstance.put(`/api/v1/loans/${loanId}/guarantees/${guaranteeId}`, data)
    return response.data
  },

  removeGuarantee: async (loanId: number, guaranteeId: number) => {
    const response = await axiosInstance.delete(`/api/v1/loans/${loanId}/guarantees/${guaranteeId}`)
    return response.data
  }
}
