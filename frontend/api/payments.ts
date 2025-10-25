import { axiosInstance } from './axios'

export interface Payment {
  payment_id: number
  loan_id: number
  payment_date: string
  principal_paid: number
  interest_paid: number
  created_at: string
}

export interface PaymentCreate {
  loan_id: number
  payment_date: string
  principal_paid: number
  interest_paid: number
}

export interface PaymentUpdate {
  payment_date?: string
  principal_paid?: number
  interest_paid?: number
}

export interface PaymentTotals {
  total_principal_paid: number
  total_interest_paid: number
  total_amount_paid: number
  total_payments_count: number
}

export interface MemberPaymentSummary {
  member_id: number
  as_guarantor: {
    principal_paid: number
    interest_paid: number
    total_paid: number
  }
  as_borrower: {
    principal_paid: number
    interest_paid: number
    total_paid: number
  }
}

export const paymentsAPI = {
  getPayments: async (params?: {
    skip?: number
    limit?: number
    loan_id?: number
    member_id?: number
    start_date?: string
    end_date?: string
  }) => {
    const response = await axiosInstance.get('/api/v1/payments', { params })
    return response.data
  },

  getPayment: async (id: number): Promise<Payment> => {
    const response = await axiosInstance.get(`/api/v1/payments/${id}`)
    return response.data
  },

  createPayment: async (data: PaymentCreate): Promise<Payment> => {
    const response = await axiosInstance.post('/api/v1/payments', data)
    return response.data
  },

  updatePayment: async (id: number, data: PaymentUpdate): Promise<Payment> => {
    const response = await axiosInstance.put(`/api/v1/payments/${id}`, data)
    return response.data
  },

  deletePayment: async (id: number) => {
    const response = await axiosInstance.delete(`/api/v1/payments/${id}`)
    return response.data
  },

  getPaymentTotals: async (params?: {
    start_date?: string
    end_date?: string
    loan_id?: number
  }): Promise<PaymentTotals> => {
    const response = await axiosInstance.get('/api/v1/payments/summary/totals', { params })
    return response.data
  },

  getMemberPaymentSummary: async (memberId: number, params?: {
    start_date?: string
    end_date?: string
  }): Promise<MemberPaymentSummary> => {
    const response = await axiosInstance.get(`/api/v1/payments/summary/by-member/${memberId}`, { params })
    return response.data
  }
}
