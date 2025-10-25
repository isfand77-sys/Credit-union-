import React from 'react'
import { Routes, Route } from 'react-router-dom'
import MemberHeader from '../components/layout/MemberHeader'
import MemberOverview from '../components/member/MemberOverview'
import MemberTransactions from '../components/member/MemberTransactions'
import MemberLoans from '../components/member/MemberLoans'
import MemberDistributions from '../components/member/MemberDistributions'

const MemberDashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-100">
      <MemberHeader />
      
      <main className="container mx-auto px-6 py-8">
        <Routes>
          <Route path="/" element={<MemberOverview />} />
          <Route path="/transactions" element={<MemberTransactions />} />
          <Route path="/loans" element={<MemberLoans />} />
          <Route path="/distributions" element={<MemberDistributions />} />
        </Routes>
      </main>
    </div>
  )
}

export default MemberDashboard
