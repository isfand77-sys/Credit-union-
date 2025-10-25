import React, { useState } from 'react'
import { Routes, Route } from 'react-router-dom'
import Sidebar from '../components/layout/Sidebar'
import Header from '../components/layout/Header'
import Dashboard from '../components/admin/Dashboard'
import OrganizationsTable from '../components/admin/OrganizationsTable'
import MembersTable from '../components/admin/MembersTable'
import LoansTable from '../components/admin/LoansTable'
import PaymentsTable from '../components/admin/PaymentsTable'
import DistributionsTable from '../components/admin/DistributionsTable'
import Reports from '../components/admin/Reports'

const AdminDashboard: React.FC = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header onMenuClick={() => setSidebarOpen(true)} />
        
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-100">
          <div className="container mx-auto px-6 py-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/organizations" element={<OrganizationsTable />} />
              <Route path="/members" element={<MembersTable />} />
              <Route path="/loans" element={<LoansTable />} />
              <Route path="/payments" element={<PaymentsTable />} />
              <Route path="/distributions" element={<DistributionsTable />} />
              <Route path="/reports" element={<Reports />} />
            </Routes>
          </div>
        </main>
      </div>
    </div>
  )
}

export default AdminDashboard
